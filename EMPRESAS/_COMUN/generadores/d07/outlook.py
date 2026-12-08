"""Correo - Outlook: the four shared mailboxes (commerciale@, qualita@, amministrazione@, gare@), one .eml per message in
'Posta in arrivo' and 'Posta inviata'.

Flows built from the truth: private clinics' orders by email and some confirmations, EU manufacturers' invoices,
hospitals' payment advices, copies of invoices that the SdI could not deliver, the unpaid Ri.Ba., the payroll consultant's
monthly cost summary (sent in copy to amministrazione@), manufacturers' regulatory mail (FSCA draft, recall, certificates),
hospitals asking for declarations, tender clarifications and the tenders office's working mail. Plus newsletters and spam."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (D, OUTLOOK, CLI, SUP, ART, ORD, OLINES, DDT, INV, INV_BY, INC, APPL, PINV, FSCA, FSCA_CLI, LOT, MOV,
                   CERT, GARE, CTR, GLOT, PAYROLL, P, TEAM, team_mail, firma, firma_team, MAILBOX, DOMAIN, RAGIONE, SEDE, TEL,
                   ALESSANDRO, GIULIA, FRANCESCA, LUCA, MARCO, CHIARA, ELENA, DAVIDE, SARA, ROBERTO, VALENTINA, BANK2,
                   dd, dec, d_it, d_de, eur, m2, mese, R, sample, MESI, SUMMARY)
from . import mailx as M
from .fatturapa import eu_invoice_pdf, eu_file_name, active_invoice_pdf
from .i18n import FOREIGN_DESC

COM, QUAL, AMM, GARE_BOX = (MAILBOX[k] for k in ("commerciale", "qualita", "amministrazione", "gare"))
BOXES = {"commerciale": COM, "qualita": QUAL, "amministrazione": AMM, "gare": GARE_BOX}


def a(name, mail):
    return M.addr(name, mail)


def person_mail(code, seed=""):
    """Contact at a customer: nome.cognome@dominio (or the purchasing mailbox)."""
    c = CLI[code]
    name = c["contatto"].replace("Dott.ssa ", "").replace("Dott. ", "").replace("Suor ", "").replace("Ing. ", "")
    parts = name.lower().replace("'", "").split()
    return f"{parts[0]}.{parts[-1]}@{c['email'].split('@')[1]}"


MSGS = []  # dict(box, folder, frm, to, cc, subject, date, body, atts, meta, mid, irt)


def add(box, folder, frm, to, subject, date, body, cc=None, atts=(), irt=None, refs=None, mid=None, **meta):
    dom = frm.split("@")[-1].strip(">")
    mid = mid or M.msgid(dom, frm, subject, date.isoformat())
    MSGS.append(dict(box=box, folder=folder, frm=frm, to=to if isinstance(to, list) else [to], cc=cc or [], subject=subject,
                     date=date, body=body, atts=list(atts), meta=meta, mid=mid, irt=irt, refs=refs))
    return mid


def deliver(frm, to, subject, date, body, cc=None, atts=(), irt=None, refs=None, **meta):
    """Put one message in every exported mailbox it touches: sent folder of the shared sender, inbox of the shared
    recipients (to or cc). Same bytes in each copy."""
    allr = (to if isinstance(to, list) else [to]) + (cc or [])
    dom = frm.split("@")[-1].strip(">")
    mid = M.msgid(dom, frm, subject, date.isoformat())
    placed = False
    for k, box in BOXES.items():
        if box in frm:
            add(k, "Posta inviata", frm, to, subject, date, body, cc, atts, irt, refs, mid, **meta)
            placed = True
    for k, box in BOXES.items():
        if any(box in x for x in allr) and box not in frm:
            add(k, "Posta in arrivo", frm, to, subject, date, body, cc, atts, irt, refs, mid, **meta)
            placed = True
    assert placed, subject
    return mid


# ------------------------------------------------------------------ attachments
def order_attachment(o, style):
    c = CLI[o["cliente"]]
    lines = OLINES[o["id"]]
    ref = o["rif_cliente"] or f"del {d_it(o['data'])}"
    if style == "xlsx":
        rows = [[f"ORDINE {c['nickname'].upper()} {ref}", None, None, None], [None, None, None, None],
                ["Codice Medivalle", "Descrizione", "Quantità", "Note"]]
        for l in lines:
            rows.append([l["articolo"], ART[l["articolo"]]["descrizione"], int(l["qta"]), ""])
        rows += [[None, None, None, None], ["Consegna:", f"{c['indirizzo']} - {c['comune']}", None, None]]
        return (f"Ordine {c['nickname']} {d_it(o['data']).replace('/', '-')}.xlsx",
                D.xlsx_bytes([{"name": "Ordine", "rows": rows, "bold_rows": [0, 2], "freeze": False}], creator=c["contatto"],
                             when=dt.datetime.fromisoformat(o["data"] + "T08:30")))
    S = D.styles(9)
    story = [D.P(c["ragione_sociale"], "h2", S=S), D.P(f"{c['indirizzo']} - {c['cap']} {c['comune']} ({c['provincia']})\n"
                                                       f"P.IVA {c['partita_iva']}", "s", S=S), D.Spacer(1, 6 * D.mm),
             D.P(f"ORDINE DI ACQUISTO {o['rif_cliente'] or ''}".strip(), "h2", S=S),
             D.P(f"Data: {d_it(o['data'])}\nFornitore: {RAGIONE}\nConsegna: {c['indirizzo']}, {c['comune']}", "n", S=S),
             D.Spacer(1, 4 * D.mm)]
    rows = [["Pos.", "Codice", "Descrizione", "Q.tà"]]
    for k, l in enumerate(lines, 1):
        rows.append([k, l["articolo"], ART[l["articolo"]]["descrizione"], D.num(l["qta"], 0)])
    story.append(D.table(rows, [10 * D.mm, 28 * D.mm, 110 * D.mm, 20 * D.mm], right=(3,), font_size=8, S=S))
    story += [D.Spacer(1, 6 * D.mm), D.P("Prezzi e condizioni come da accordi in essere. Si prega di indicare sul DDT il numero d'ordine.", "s", S=S),
              D.Spacer(1, 8 * D.mm), D.P(f"{c['contatto']}\n{c['ruolo_contatto']}", "n", S=S)]
    data = D.pdf_bytes(story, title="Ordine", author=c["contatto"], creator="Microsoft Word")
    name = f"{'ORD_' + o['rif_cliente'].split()[-1].replace('/', '_') if o['rif_cliente'] else 'ordine ' + d_it(o['data']).replace('/', '.')}.pdf"
    return (D.fname(name), data)


def payroll_xlsx(y, m):
    rows = [[f"STUDIO PAGHE ZANARDI & ASSOCIATI - Riepilogo costo del personale {mese(y, m)}", None, None, None, None, None],
            [f"Cliente: {RAGIONE} - riservato", None, None, None, None, None], [None] * 6,
            ["Reparto", "Dipendenti", "Retribuzione lorda", "Contributi c/azienda", "TFR maturato", "Costo totale"]]
    tot = [0, Decimal(0), Decimal(0), Decimal(0), Decimal(0)]
    for r in PAYROLL:
        if r["mese"] == f"{y}-{m:02d}":
            vals = [int(r["dipendenti"]), dec(r["retribuzione_lorda"]), dec(r["contributi_azienda"]), dec(r["tfr"]), dec(r["costo_totale"])]
            rows.append([r["reparto"]] + vals)
            tot = [t + v for t, v in zip(tot, vals)]
    rows.append(["TOTALE"] + tot)
    return D.xlsx_bytes([{"name": "Riepilogo", "rows": rows, "bold_rows": [0, 3, len(rows) - 1], "freeze": "A5"}],
                        creator="Studio Paghe Zanardi", when=dt.datetime(y, m, 1) + dt.timedelta(days=40))


# ------------------------------------------------------------------ flows
def clinic_orders():
    for o in sorted(ORD.values(), key=lambda o: o["id"]):
        if o["canale"] != "email":
            continue
        c = CLI[o["cliente"]]
        r = R("ord-mail", o["id"])
        style = ["pdf", "xlsx", "text"][int(D.h("style", o["cliente"], n=4), 16) % 3]
        d = M.when(o["data"], r.randint(8, 12), r.randint(0, 59), key=o["id"])
        who = person_mail(o["cliente"])
        nm = c["contatto"]
        subj = [f"Ordine materiale {c['nickname']}", f"ORDINE {o['rif_cliente']}" if o["rif_cliente"] else f"Ordine {d_it(o['data'])}",
                f"Richiesta fornitura - {c['nickname']}", "ordine", f"Ns. ordine del {d_it(o['data'])}"][int(D.h("subj", o["cliente"], n=4), 16) % 5]
        lines = OLINES[o["id"]]
        if style == "text":
            items = "\n".join(f"- {ART[l['articolo']]['descrizione'].split(',')[0]} ({l['articolo']}): {D.num(l['qta'], 0)} pz"
                              if ART[l["articolo"]]["um"] == "PZ" else
                              f"- {ART[l['articolo']]['descrizione'].split('(')[0].strip()} ({l['articolo']}): {D.num(l['qta'], 0)} conf."
                              for l in lines)
            body = (f"Buongiorno,\n\ncon la presente vi chiediamo di inviarci il seguente materiale:\n\n{items}\n\n"
                    f"Consegna come sempre presso {c['indirizzo']} (magazzino).\nGrazie e buona giornata\n\n{nm}\n{c['ruolo_contatto']}\n"
                    f"{c['ragione_sociale']}")
            atts = []
        else:
            body = (f"Buongiorno,\n\nin allegato il nostro ordine{' n. ' + o['rif_cliente'].split()[-1] if o['rif_cliente'] else ''}.\n"
                    f"Vi chiediamo cortesemente conferma della data di consegna.\n\nCordiali saluti\n\n{nm}\n{c['ruolo_contatto']}\n"
                    f"{c['ragione_sociale']}\n{c['indirizzo']} - {c['cap']} {c['comune']}")
            atts = [order_attachment(o, style)]
        mid = deliver(a(nm, who), [COM], subj, d, body, atts=atts, tipo="ordine_cliente", cliente=o["cliente"], ordine=o["id"])
        if r.random() < 0.4:
            ds = [x for x in DDT.values() if x["ordine"] == o["id"]]
            if not ds:
                continue
            who_cs = ["cs1", "cs2"][r.randint(0, 1)]
            d2 = d + dt.timedelta(minutes=r.randint(40, 200))
            if d2.hour >= 18:
                d2 = d2.replace(hour=17, minute=r.randint(0, 50))
            body2 = (f"Gentile {nm.split()[-1] if 'Dott' in nm else nm.split()[0]},\n\nconfermiamo la ricezione dell'ordine, registrato "
                     f"con il nostro numero {o['id']}.\nConsegna prevista: {d_it(ds[0]['data'])} con nostro corriere.\n\n"
                     f"Cordiali saluti\n\n{firma_team(who_cs, COM)}") + M.quote(a(nm, who), d, body)
            deliver(a(TEAM[who_cs][0], COM), [a(nm, who)], "RE: " + subj, d2, body2, irt=mid, tipo="conferma_ordine",
                    cliente=o["cliente"], ordine=o["id"])


def commercial_misc():
    # H01 Haverford price increase, forwarded to the tenders office
    h = SUP["M07"]
    d = M.when("2026-06-04", 14, 12)
    body = ("Dear Luca,\n\nI hope this finds you well.\n\nFurther to our call last week, I am writing to confirm that, due to the "
            "sustained increase in the cost of medical-grade stainless steel and titanium alloys and of sterilisation services, "
            "Haverford Surgical will apply a price adjustment of 3% on all linear cutters, circular staplers and reloads "
            "(product codes HSL-LC60, HSL-RL60-B, HSL-RL60-G, HSL-CS28) with effect from 1 September 2026. Skin staplers "
            "(HSL-SK35) are not affected.\n\nThe updated distributor price list will be sent by our customer service team in "
            "August. Orders confirmed before 31 August will be invoiced at current prices.\n\nI appreciate this is not welcome "
            "news, and I am happy to discuss how we can support you with your tender customers.\n\nKind regards,\n\n"
            f"Ciarán Doyle\nSouthern Europe Distribution Manager\n{h['ragione_sociale']}\n{h['indirizzo']}, {h['citta']}\n"
            "Mobile +353 87 214 6630")
    mid = deliver(a("Ciarán Doyle", f"c.doyle@{h['email_dominio']}"), [a(LUCA["name"], LUCA["email"])], "Price adjustment effective 1 September 2026",
                  d, body, cc=[COM], hecho="H01", tipo="fabbricante")
    d2 = M.when("2026-06-05", 9, 3)
    deliver(a(LUCA["name"], LUCA["email"]), [a(CHIARA["name"], CHIARA["email"]), GARE_BOX], "I: Price adjustment effective 1 September 2026",
            d2, ("Chiara,\nHaverford aumenta del 3% suturatrici e ricariche dal 1° settembre (non le cutanee). Sul contratto con "
                 "Pianura Estense siamo stretti: prepariamo l'istanza di revisione prezzi per il lotto 1? Fammi sapere cosa ti serve.\n\n"
                 "Luca\n\n" + firma("mv04")) + M.quote(a("Ciarán Doyle", f"c.doyle@{h['email_dominio']}"), d, body, "en"),
            cc=[COM], irt=mid, hecho="H01", tipo="interno")
    # summer closure notice
    deliver(a(SARA["name"], COM), [COM], "Chiusura estiva magazzino 10-21 agosto 2026", M.when("2026-07-20", 10, 30),
            ("Gentili Clienti,\n\nvi informiamo che il nostro magazzino di Granarolo dell'Emilia resterà chiuso per la pausa estiva "
             "da lunedì 10 a venerdì 21 agosto 2026 compresi. Gli ordini ricevuti entro mercoledì 5 agosto saranno evasi entro "
             "venerdì 7 agosto; quelli successivi a partire da lunedì 24 agosto.\n\nPer urgenze relative a forniture "
             "ospedaliere è attivo il numero di reperibilità +39 335 718 2290.\n\nCordiali saluti\n\n" + firma("mv09", box=COM)),
            tipo="comunicazione_clienti")
    # complaints
    c02 = CLI["C02"]
    d = M.when("2026-08-25", 9, 12)
    body = ("Buongiorno,\nil materiale ordinato il 6 agosto non è ancora arrivato e abbiamo le sale operatorie che ripartono "
            "giovedì. Potete dirmi quando consegnate?\nGrazie\n\n" + f"{c02['contatto']}\n{c02['ragione_sociale']}")
    mid = deliver(a(c02["contatto"], person_mail("C02")), [COM], "Consegna in ritardo!!", d, body, tipo="reclamo", cliente="C02")
    deliver(a(TEAM["cs1"][0], COM), [a(c02["contatto"], person_mail("C02"))], "RE: Consegna in ritardo!!", d + dt.timedelta(minutes=47),
            ("Gentile sig.ra Ghini,\nci scusiamo per il disagio: il vostro ordine è arrivato durante la chiusura estiva del "
             "magazzino (10-21 agosto) ed è in preparazione oggi. La consegna è prevista per domani mattina.\n\n"
             "Cordiali saluti\n\n" + firma_team("cs1", COM)) + M.quote(a(c02["contatto"], person_mail("C02")), d, body),
            irt=mid, tipo="reclamo", cliente="C02")
    c12 = CLI["C12"]
    d = M.when("2026-10-06", 11, 40)
    body = ("Buongiorno,\nnella consegna di ieri due cartoni di camici taglia L sono arrivati schiacciati e una confezione è aperta. "
            "Vi mando le foto. Potete sostituirli?\n\nDaniele Fabbri\nResponsabile approvvigionamenti\nVilla Tamerici")
    img = _photo("camici", 0)
    mid = deliver(a(c12["contatto"], person_mail("C12")), [COM], "camici danneggiati", d, body,
                  atts=[("IMG_20261006_103522.jpg", img, "image/jpeg")], tipo="reclamo", cliente="C12")
    deliver(a(TEAM["cs2"][0], COM), [a(c12["contatto"], person_mail("C12"))], "RE: camici danneggiati", d + dt.timedelta(hours=2),
            ("Buongiorno sig. Fabbri,\ngrazie per la segnalazione. Abbiamo aperto la non conformità con il corriere; i camici "
             "verranno sostituiti con la prossima consegna, senza addebito. Le chiediamo di conservare i cartoni fino al ritiro.\n\n"
             "Cordiali saluti\n\n" + firma_team("cs2", COM)) + M.quote(a(c12["contatto"], person_mail("C12")), d, body),
            irt=mid, tipo="reclamo", cliente="C12")
    # price list to a clinic contact
    c14 = CLI["C14"]
    try:
        lst = M.att("acquisti", "listino_vendita_bytes")
        atts = [("Listino Medivalle 2026.xlsx", lst)]
    except Exception:
        atts = []
    deliver(a(MARCO["name"], MARCO["email"]), [a(c14["contatto"], person_mail("C14"))], "Listino prezzi 2026 Medivalle",
            M.when("2026-09-10", 16, 5),
            (f"Gentile sig.ra Ugolotti,\n\ncome d'accordo al telefono le invio il nostro listino 2026. Per il Poliambulatorio "
             f"San Felice resta confermato lo sconto del {CLI['C14']['sconto_listino_pct']}% sui prezzi di listino, pagamento "
             "Ri.Ba. 60 gg d.f.f.m.\n\nResto a disposizione per qualsiasi necessità.\n\n" + firma("mv05")),
            cc=[COM], atts=atts, tipo="listino", cliente="C14")


def _photo(seed, k):
    from PIL import Image, ImageDraw, ImageFilter
    import io
    r = R("photo", seed, k)
    im = Image.new("RGB", (800, 600), (r.randint(150, 190), r.randint(140, 170), r.randint(110, 140)))
    d = ImageDraw.Draw(im)
    for i in range(6):
        x, y = r.randint(50, 600), r.randint(50, 420)
        d.rectangle([x, y, x + r.randint(120, 220), y + r.randint(80, 160)], fill=(r.randint(170, 220), r.randint(150, 190), r.randint(110, 150)),
                    outline=(90, 70, 50), width=3)
        d.line([x, y, x + r.randint(60, 200), y + r.randint(30, 120)], fill=(60, 50, 40), width=2)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=70)
    return b.getvalue()


def quality_mail():
    v = SUP["M01"]
    fs = FSCA["FSCA-VT-2026-07"]
    # H05: the email copy of the FSCA carries rev. 0 (one lot only)
    d = M.when("2026-10-13", 17, 46)
    body = ("Gentile Dott.ssa Marino,\n\nin anticipo rispetto alla comunicazione ufficiale via PEC, Le invio l'avviso di sicurezza "
            "relativo al CVC 3 lumi 7 Fr (REF VT-CV3-7020). La preghiamo di procedere con la messa in quarantena dei lotti "
            "indicati e con l'informativa ai clienti.\n\nResto a disposizione per qualsiasi chiarimento.\n\nCordiali saluti\n\n"
            f"Dott.ssa Marta Silvestri\nRegulatory Affairs Manager\n{v['ragione_sociale']}\nStrada Agazzana 112 - 29122 Piacenza\n"
            "Tel. +39 0523 418 220")
    deliver(a("Marta Silvestri", f"m.silvestri@{v['email_dominio']}"), [QUAL], "AVVISO DI SICUREZZA URGENTE - FSCA-VT-2026-07 - Catetere "
            "venoso centrale 3 lumi 7 Fr 20 cm (REF VT-CV3-7020)", d, body,
            atts=[("FSN_FSCA-VT-2026-07.pdf", M.att("qualita", "fsca_notice_bytes", "FSCA-VT-2026-07", 0))], hecho="H05", tipo="fsca",
            allegato_versione="rev. 0")
    # quarantine: stock of the FSCA lots at 13/10 from the stock movements
    lots = fs["lotti"].split("|")
    stock = {l: sum(int(m["qta"]) * int(m["segno"]) for m in MOV if m["lotto"] == l and m["data"] <= "2026-10-13") for l in lots}
    for l in lots:
        if LOT[l]["apertura"] == "true":
            stock[l] += int(LOT[l]["qta_caricata"]) - sum(int(m["qta"]) for m in MOV if m["lotto"] == l and m["causale"] == "CAR")
    d = M.when("2026-10-14", 8, 20)
    body = ("Davide,\nè arrivato ieri sera l'avviso Valtrebbia sui CVC 3 lumi (MV-CVC-0715). Blocca subito in TeamSystem e metti "
            f"in quarantena (scaffale QUA) i lotti {' e '.join(lots)}. Mi mandi le giacenze appena fatto il conteggio?\n"
            "Da oggi su quell'articolo si spedisce solo il lotto sostitutivo arrivato ieri.\n\nGrazie\nElena")
    mid = deliver(a(ELENA["name"], ELENA["email"]), [a(DAVIDE["name"], DAVIDE["email"])], "Quarantena lotti CVC 3 lumi - FSCA Valtrebbia",
                  d, body, cc=[QUAL], tipo="fsca_interno")
    deliver(a(DAVIDE["name"], DAVIDE["email"]), [a(ELENA["name"], ELENA["email"])], "R: Quarantena lotti CVC 3 lumi - FSCA Valtrebbia",
            d + dt.timedelta(hours=2, minutes=15),
            ("Fatto. Lotti bloccati e spostati in QUA:\n" + "\n".join(f"- {l}: {stock[l]} pz" for l in lots) +
             "\n\nDavide\n\n" + firma("mv08")) + M.quote(a(ELENA["name"], ELENA["email"]), d, body), cc=[QUAL], irt=mid, tipo="fsca_interno")
    # customers send back the reply form
    for fc in FSCA_CLI:
        if fc["avviso"] != "FSCA-VT-2026-07" or fc["comunicato"] != "true":
            continue
        c = CLI[fc["cliente"]]
        r = R("reply", fc["cliente"])
        d = M.when(f"2026-10-{r.randint(19, 27)}", r.randint(9, 16), r.randint(0, 59))
        form = M.att("qualita", "fsca_reply_form_bytes", "FSCA-VT-2026-07", 1)
        import tempfile, os
        with tempfile.TemporaryDirectory() as td:
            pin, pout = os.path.join(td, "f.pdf"), os.path.join(td, "s.pdf")
            open(pin, "wb").write(form)
            D.scan(pin, pout, seed=f"reply-{fc['cliente']}", when=d.date())
            scan = open(pout, "rb").read()
        deliver(a(c["contatto"], person_mail(fc["cliente"])), [QUAL], f"R: Avviso di sicurezza FSCA-VT-2026-07 - modulo di riscontro",
                d, (f"Buongiorno,\nin allegato il modulo di riscontro compilato. Le unità residue sono in quarantena in farmacia, "
                    f"restiamo in attesa del ritiro.\n\nCordiali saluti\n{c['contatto']}\n{c['ragione_sociale']}"),
                atts=[(f"scan_{d.strftime('%Y%m%d')}_{r.randint(100, 999)}.pdf", scan)], tipo="fsca_riscontro", cliente=fc["cliente"])
    # Kessler recall
    k = SUP["M05"]
    d = M.when("2026-11-09", 15, 31)
    deliver(a("Michael Brugger", f"m.brugger@{k['email_dominio']}"), [QUAL], "Rückruf / Richiamo volontario Charge " + FSCA["RICH-KW-2026-03"]["lotti"]
            + " - PU-Schaumverband mit Haftrand 10 x 10 cm (KW-PUB-1010)", d,
            ("Sehr geehrte Frau Marino,\n\nleider müssen wir Sie über einen freiwilligen Rückruf der o. g. Charge informieren. Bei "
             "einer internen Prüfung wurde festgestellt, dass ein Teil der Siegelnähte der Einzelverpackungen nicht den "
             "Spezifikationen entspricht; die Sterilität kann daher nicht gewährleistet werden.\n\nBitte stoppen Sie umgehend "
             "die Auslieferung, informieren Sie Ihre Kunden und senden Sie uns die Restbestände zurück. Die italienische "
             "Übersetzung des Kundenschreibens finden Sie im Anhang.\n\nMit freundlichen Grüßen\n\nMichael Brugger\n"
             f"Qualitätsmanagementbeauftragter\n{k['ragione_sociale']}\n{k['indirizzo']}, {k['cap']} {k['citta']}"),
            atts=[("Kessler Rueckruf RICH-KW-2026-03.pdf", M.att("qualita", "recall_letter_bytes", "de")),
                  ("Kessler richiamo - traduzione IT.pdf", M.att("qualita", "recall_letter_bytes", "it"))], tipo="richiamo")
    # H04 Orthelia
    o = SUP["M02"]
    d = M.when("2026-09-08", 12, 4)
    body = ("Gentile Elena,\n\nTi informo che l'audit di rinnovo del certificato MDR per le viti (CME-MDR-2981-0291) da parte di "
            "CertiMed, inizialmente previsto a luglio, è stato riprogrammato a novembre per indisponibilità degli auditor. "
            "Nel frattempo il certificato resta valido e le forniture proseguono regolarmente. Ti invierò il nuovo certificato "
            "appena emesso.\n\nUn caro saluto\n\nIng. Chiara Vezzali\nQuality & Regulatory Manager\nOrthelia Implants S.r.l.\n"
            "Via Giacomo Brodolini 7 - 41037 Mirandola (MO)")
    mid = deliver(a("Chiara Vezzali", f"c.vezzali@{o['email_dominio']}"), [QUAL], "Rinnovo certificato MDR viti - aggiornamento",
                  d, body, hecho="H04", tipo="certificati")
    deliver(a(ELENA["name"], QUAL), [a("Chiara Vezzali", f"c.vezzali@{o['email_dominio']}")], "R: Rinnovo certificato MDR viti - aggiornamento",
            d + dt.timedelta(hours=3, minutes=12),
            "Grazie Chiara, resto in attesa del nuovo certificato.\nUn saluto\nElena\n\n" + firma("mv07", box=QUAL) +
            M.quote(a("Chiara Vezzali", f"c.vezzali@{o['email_dominio']}"), d, body), irt=mid, hecho="H04", tipo="certificati")
    # Nordhavn new certificate
    n = SUP["M08"]
    deliver(a("Rasmus Holm", f"rh@{n['email_dominio']}"), [QUAL], "New MDR certificate SNB-MDR-2917-01164 - Nordhavn Respiratory",
            M.when("2026-08-03", 10, 18),
            ("Dear Ms Marino,\n\nPlease find attached our new EU quality management system certificate under Regulation (EU) "
             "2017/745 (SNB-MDR-2917-01164), issued by Shannon Notified Body on 1 August 2026, together with the updated EU "
             "declarations of conformity. The new certificate replaces our MDD certificate SNB-CE-2917-00218.\n\nBest regards,\n\n"
             f"Rasmus Holm\nQA/RA Manager\n{n['ragione_sociale']}\n{n['indirizzo']}, {n['cap']} {n['citta']}, Denmark"),
            atts=[("SNB-MDR-2917-01164.pdf", M.att("qualita", "cert_pdf_bytes", "CRT-10")),
                  ("EU DoC circuits 2026.pdf", M.att("qualita", "doc_pdf_bytes", "DOC-15")),
                  ("EU DoC HME masks 2026.pdf", M.att("qualita", "doc_pdf_bytes", "DOC-16"))], tipo="certificati")
    # Haverford: recertification audit
    h = SUP["M07"]
    deliver(a("Helen Whitcombe", f"h.whitcombe@{h['email_dominio']}"), [QUAL], "Haverford Surgical - recertification audit January 2027",
            M.when("2026-10-28", 13, 55),
            ("Dear Elena,\n\nFor your records: Shannon Notified Body will carry out the recertification audit of our quality "
             "management system on 18-20 January 2027. Our current certificate SNB-MDR-2917-00731 is valid until 31 January 2027. "
             "We will share the renewed certificate as soon as it is issued.\n\nKind regards,\n\nDr Helen Whitcombe\n"
             "Head of Regulatory Affairs, Haverford Surgical Ltd"), tipo="certificati")
    # hospital asks for a declaration (P02) and a clinic (C13)
    p02 = CLI["P02"]
    d = M.when("2026-07-14", 9, 40)
    body = ("Buongiorno,\nper l'aggiornamento del fascicolo dei dispositivi in uso vi chiediamo dichiarazione di conformità UE e "
            "certificato CE in corso di validità dei cateteri venosi centrali forniti (lotto 1 della gara).\nGrazie\n\n"
            f"{p02['contatto']}\n{p02['ruolo_contatto']}\nPoliclinico Felsineo")
    mid = deliver(a(p02["contatto"], person_mail("P02")), [QUAL], "Richiesta DoC e certificato CE - CVC", d, body, tipo="richiesta_certificati", cliente="P02")
    deliver(a(TEAM["qual1"][0], QUAL), [a(p02["contatto"], person_mail("P02"))], "R: Richiesta DoC e certificato CE - CVC",
            d + dt.timedelta(hours=5), ("Gentile Dott. Righini,\nin allegato quanto richiesto.\nCordiali saluti\n\n" + firma_team("qual1", QUAL))
            + M.quote(a(p02["contatto"], person_mail("P02")), d, body), irt=mid,
            atts=[("CE_cert_0412_Valtrebbia_CVC.pdf", M.att("qualita", "cert_pdf_bytes", "CRT-01")),
                  ("DoC CVC Valtrebbia.pdf", M.att("qualita", "doc_pdf_bytes", "DOC-01"))], tipo="richiesta_certificati", cliente="P02")
    c13 = CLI["C13"]
    d = M.when("2026-11-05", 15, 2)
    body = "Buonasera,\nci servirebbe la dichiarazione di conformità delle placche radio distale per l'accreditamento. Grazie\nMatteo Corradini"
    mid = deliver(a(c13["contatto"], person_mail("C13")), [QUAL], "dichiarazione conformità placche", d, body, tipo="richiesta_certificati", cliente="C13")
    deliver(a(ELENA["name"], QUAL), [a(c13["contatto"], person_mail("C13"))], "R: dichiarazione conformità placche", d + dt.timedelta(hours=18),
            "Buongiorno Dott. Corradini,\nle invio la dichiarazione di conformità delle placche Orthelia.\nCordiali saluti\n\n" +
            firma("mv07", box=QUAL) + M.quote(a(c13["contatto"], person_mail("C13")), d, body), irt=mid,
            atts=[("DoC placche Orthelia.pdf", M.att("qualita", "doc_pdf_bytes", "DOC-05"))], tipo="richiesta_certificati", cliente="C13")


def admin_mail():
    # EU manufacturers' invoices (same PDF as in the SdI folder)
    acct = {"M04": ("Buchhaltung Steriltex", "rechnungen"), "M05": ("Kessler Debitorenbuchhaltung", "debitoren"),
            "M06": ("Lindauer Handschuhwerk - Buchhaltung", "buchhaltung"), "M07": ("Haverford Surgical Europe - Accounts Receivable", "ar"),
            "M08": ("Nordhavn Respiratory - Finance", "invoice")}
    for pi in sorted(PINV, key=lambda p: (p["data_ricezione"], p["id"])):
        if pi["canale"] != "pdf_ue":
            continue
        s = SUP[pi["fornitore"]]
        de = s["lingua"] == "de"
        nm, loc = acct[pi["fornitore"]]
        d = M.when(pi["data_ricezione"], R("eu", pi["id"]).randint(7, 11), R("eu2", pi["id"]).randint(0, 59))
        body = ((f"Sehr geehrte Damen und Herren,\n\nanbei erhalten Sie unsere Rechnung Nr. {pi['numero']} vom {d_de(pi['data'])} "
                 "als PDF.\n\nMit freundlichen Grüßen\n" + nm) if de else
                (f"Dear Sir or Madam,\n\nPlease find attached invoice {pi['numero']} dated {dd(pi['data']).strftime('%d/%m/%Y')}.\n\n"
                 f"Kind regards,\n{nm}"))
        deliver(a(nm, f"{loc}@{s['email_dominio']}"), [AMM], (f"Rechnung {pi['numero']}" if de else f"Invoice {pi['numero']} - {s['ragione_sociale']}"),
                d, body, atts=[(eu_file_name(pi), eu_invoice_pdf(pi))], tipo="fattura_fornitore_ue", fattura=pi["id"])
    # hospitals' payment advices
    incd = defaultdict(list)
    for x in APPL:
        incd[x["incasso"]].append(x)
    for inc in INC:
        if inc["canale"] != "bonifico_pa":
            continue
        c = CLI[inc["cliente"]]
        r = R("pay-adv", inc["id"])
        d = M.when(inc["data"], r.randint(6, 8), r.randint(0, 59))
        rows = "\n".join(f"  {_num_of(x['fattura']):<12} {('€ ' + D.num(dec(x['importo']))):>16}" for x in incd[inc["id"]])
        body = (f"COMUNICAZIONE DI AVVENUTO PAGAMENTO\n\nBeneficiario: {RAGIONE.upper()} - P.IVA 04182730376\n"
                f"{inc['riferimento'].upper()} - data valuta {d_it(inc['data'])}\nImporto netto pagato: € {D.num(dec(inc['importo']))}\n"
                f"IBAN accredito: {__import__('d07.base', fromlist=['BANK1']).BANK1['iban']}\n\nDocumenti pagati (imponibile; IVA versata "
                f"dall'ente ai sensi dell'art. 17-ter DPR 633/72):\n{rows}\n\nMessaggio generato automaticamente dal sistema "
                f"contabile di {c['ragione_sociale']}. Non rispondere a questo indirizzo.")
        deliver(a(f"{c['nickname']} - Ragioneria", f"noreply-pagamenti@{c['email'].split('@')[1]}"), [AMM],
                f"Avviso di pagamento {inc['riferimento']} - {c['nickname']}", d, body, tipo="avviso_pagamento", incasso=inc["id"], cliente=inc["cliente"])
    # copies of invoices that the SdI could not deliver (San Vitale)
    c11 = CLI["C11"]
    for inv in INV:
        if inv["stato_sdi"] != "mancata_consegna":
            continue
        d = M.when(inv["data_invio"], 15, R("mc", inv["id"]).randint(0, 59))
        body = (f"Gentile {c11['contatto']},\n\nle trasmettiamo in allegato copia della {'nota di credito' if inv['tipo_documento'] == 'TD04' else 'fattura'} "
                f"n. {inv['numero']} del {d_it(inv['data'])}. Il Sistema di Interscambio non ha potuto recapitarla perché non risulta "
                "registrato un indirizzo telematico (codice destinatario o PEC): l'originale è a vostra disposizione nell'area "
                "riservata \"Fatture e Corrispettivi\" dell'Agenzia delle Entrate.\n\nCordiali saluti\n\n" + firma_team("amm1", AMM))
        deliver(a(TEAM["amm1"][0], AMM), [a(c11["contatto"], c11["email"])], f"Fattura {inv['numero']} - copia di cortesia (non recapitata tramite SdI)",
                d, body, atts=[(f"Fattura_{inv['numero'].replace('/', '_')}.pdf", active_invoice_pdf(inv))], tipo="copia_fattura",
                fattura=inv["id"], cliente="C11")
    # the unpaid Ri.Ba. (H07)
    ins = next(i for i in INC if i["esito"] == "insoluto")
    inv = INV_BY[next(x["fattura"] for x in APPL if x["incasso"] == ins["id"])]
    c07 = CLI["C07"]
    d = M.when("2026-10-05", 8, 2)
    deliver(a("Banca Agricola del Reno - Servizio Portafoglio", "portafoglio@banca-agricola-reno.it"), [AMM],
            "Comunicazione esito effetti - richiamo per insoluto", d,
            (f"Gentile Cliente,\n\nsi comunica che il seguente effetto presentato all'incasso è stato restituito insoluto:\n\n"
             f"Tipo: RI.BA.  Debitore: {c07['ragione_sociale'].upper()}\nScadenza: {d_it(inv['scadenza'])}  Importo: € {D.num(dec(inv['totale']))}\n"
             f"Riferimento: fattura {inv['numero']} del {d_it(inv['data'])}\nCausale insoluto: effetto non pagato - mancanza fondi\n"
             f"Spese e commissioni addebitate: € 7,50\n\nL'importo è stato stornato dal conto anticipi in data {d_it(add_days(ins['data'], 4))}.\n\n"
             f"{BANK2['nome']} - {BANK2['filiale']}\nQuesta comunicazione è generata automaticamente."), hecho="H07", tipo="banca")
    d = M.when("2026-10-07", 16, 22)
    deliver(a(c07["contatto"], person_mail("C07")), [AMM], "R: Ri.Ba. insoluta - fattura " + inv["numero"], d,
            ("Buonasera,\nabbiamo ricevuto la vostra PEC. Purtroppo stiamo aspettando il saldo delle rette da parte della Regione e "
             "dell'AUSL, che è in ritardo di due mesi. Vi chiediamo la cortesia di pazientare fino a fine novembre, poi "
             "salderemo tutto con un bonifico.\nCi scusiamo\n\nFranca Lodi\nCoordinatrice - RSA Il Glicine"), hecho="H07",
            tipo="sollecito", cliente="C07")
    # payroll consultant (in copy to amministrazione@: visible to accounts payable)
    for (y, m) in [(2026, k) for k in range(6, 12)]:
        d = M.when(add_days(f"{y}-{m:02d}-01", 40 if m < 12 else 40)[:10] if False else _payday(y, m), 11, R("pay", y, m).randint(0, 59))
        deliver(a("Studio Paghe Zanardi & Associati", f"paghe@{SUP['S04']['email_dominio']}"), [a(VALENTINA["name"], VALENTINA["email"])],
                f"Medivalle - elaborazione cedolini {mese(y, m)} e riepilogo costo del personale", d,
                (f"Gentile dott.ssa De Luca,\n\nle trasmettiamo il riepilogo del costo del personale di {mese(y, m)} per reparto. I "
                 "cedolini sono disponibili nell'area riservata del portale; F24 in scadenza il 16 del mese successivo.\n\n"
                 "Cordiali saluti\n\nUfficio paghe\nStudio Paghe Zanardi & Associati\nVia Marconi 47 - 40122 Bologna"),
                cc=[AMM], atts=[(f"Riepilogo costo personale {MESI[m - 1]} {y}.xlsx", payroll_xlsx(y, m))], tipo="paghe")
    # utility and bank noise
    for k, (y, m) in enumerate([(2026, x) for x in range(6, 12)]):
        deliver(a("Energia Felsinea", "bollette@energiafelsinea.it"), [AMM], f"La sua bolletta di {mese(y, m)} è disponibile",
                M.when(f"{y}-{m:02d}-{R('en', m).randint(3, 9):02d}", 5, 12),
                ("Gentile Cliente,\nla bolletta del periodo è disponibile nella sua area clienti. Codice cliente 7720184511.\n"
                 "Il pagamento avverrà con addebito diretto SEPA alla scadenza.\n\nEnergia Felsinea S.p.A. - Servizio clienti business"),
                tipo="ruido")


def _num_of(inv_id):
    if inv_id in INV_BY:
        return INV_BY[inv_id]["numero"]
    from .base import OPENING
    for o in OPENING:
        if o["id"] == inv_id:
            return o["numero"]
    return inv_id


def add_days(s, n):
    return (dd(s) + dt.timedelta(days=n)).isoformat()


def _payday(y, m):
    """The consultant sends the summary around the 12th of the next month."""
    ny, nm = (y, m + 1) if m < 12 else (y + 1, 1)
    d = dt.date(ny, nm, 12)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d.isoformat()


def tenders_mail():
    g8 = GARE["G8"]
    p08 = CLI["P08"]
    cig8 = next(g["cig"] for g in GLOT if g["gara"] == "G8")
    # H06: the RUP also emails the clarifications to gare@, attaching the previous version
    deliver(a("Giovanna Tirelli", f"giovanna.tirelli@{p08['email'].split('@')[1]}"), [GARE_BOX],
            f"Procedura aperta per la fornitura triennale di cateteri venosi periferici di sicurezza - CIG {cig8} - Chiarimenti n. 2 e comunicazione",
            M.when("2026-12-02", 11, 31),
            ("Buongiorno,\n\nper comodità invio anche per posta ordinaria il documento con i chiarimenti n. 2 pubblicato oggi "
             "sulla piattaforma. Fa fede la comunicazione PEC.\n\nCordiali saluti\n\nDott.ssa Giovanna Tirelli\nUO Farmacia "
             "Territoriale - RUP\nAzienda USL Val d'Enza"),
            atts=[("Chiarimenti_n2_CVP.pdf", M.att("gare", "chiarimenti_bytes", "G8", 2, 1))], hecho="H06", tipo="gara", gara="G8",
            allegato_versione="v1")
    # price revision: draft to sign, invoicing question
    deliver(a(CHIARA["name"], GARE_BOX), [a(ALESSANDRO["name"], ALESSANDRO["email"])],
            "Istanza revisione prezzi Pianura Estense - da firmare", M.when("2026-06-16", 17, 40),
            ("Alessandro,\nin allegato l'istanza di revisione prezzi per il lotto 1 suturatrici di Pianura Estense (+3% Haverford dal "
             "1/9). Se ti va bene la firmo digitalmente a tuo nome e la mandiamo via PEC giovedì.\n\nChiara\n\n" + firma("mv06", box=GARE_BOX)),
            atts=[("Istanza revisione prezzi Lotto 1 suturatrici.pdf", M.att("gare", "revisione_richiesta_bytes"))], hecho="H02", tipo="interno")
    d = M.when("2026-09-01", 9, 17)
    body = ("Ciao Chiara,\nda oggi in TeamSystem i prezzi Haverford sono aggiornati (+3%). Per Pianura Estense li applichiamo "
            "anche noi o aspettiamo la loro risposta?\nGiulia")
    mid = deliver(a(GIULIA["name"], GIULIA["email"]), [GARE_BOX], "prezzi Haverford da settembre", d, body, cc=[AMM], tipo="interno")
    deliver(a(CHIARA["name"], GARE_BOX), [a(GIULIA["name"], GIULIA["email"])], "R: prezzi Haverford da settembre",
            d + dt.timedelta(minutes=55),
            ("Ciao Giulia,\nl'istanza è partita via PEC il 18 giugno con decorrenza 1° settembre e non abbiamo avuto risposta. "
             "Applicate pure i nuovi prezzi.\nChiara\n\n" + firma("mv06", box=GARE_BOX)) + M.quote(a(GIULIA["name"], GIULIA["email"]), d, body),
            cc=[AMM], irt=mid, tipo="interno")
    # G7 provisional guarantee
    broker = ("Broker Assicurativo Felsineo", "cauzioni@brokerfelsineo.it")
    g7 = GARE["G7"]
    d = M.when("2026-11-20", 10, 2)
    body = ("Buongiorno,\nvi chiediamo l'emissione di una garanzia provvisoria (polizza fideiussoria) per la procedura aperta "
            f"dell'AUSL Romagna Costiera \"{g7['oggetto']}\", scadenza offerte 18/12/2026 ore 12:00, lotti 3 e 4. Importo "
            "pari al 2% della base d'asta come da disciplinare (allegato), validità 180 giorni. Beneficiario: Azienda USL Romagna "
            "Costiera, Via Coriano 38, Rimini.\n\nGrazie\n\n" + firma("mv06", box=GARE_BOX))
    mid = deliver(a(CHIARA["name"], GARE_BOX), [a(*broker)], "Richiesta garanzia provvisoria - gara teli e camici AUSL Romagna Costiera",
                  d, body, atts=[("Disciplinare teli e camici.pdf", M.att("gare", "disciplinare_bytes", "G7"))], tipo="gara", gara="G7")
    deliver(a("Paola Righetti - Broker Assicurativo Felsineo", broker[1]), [GARE_BOX], "R: Richiesta garanzia provvisoria - gara teli e camici AUSL Romagna Costiera",
            M.when("2026-11-25", 12, 40),
            ("Buongiorno Chiara,\nla richiesta è in istruttoria presso la compagnia, che ha chiesto il bilancio 2025 approvato e la "
             "visura aggiornata. Contiamo di emettere la polizza nella settimana del 14 dicembre.\n\nCordiali saluti\nPaola Righetti\n"
             "Ufficio Cauzioni - Broker Assicurativo Felsineo S.r.l.") + M.quote(a(CHIARA["name"], GARE_BOX), d, body),
            irt=mid, tipo="gara", gara="G7")
    # H08 Steriltex declaration of conformity
    s = SUP["M04"]
    deliver(a(CHIARA["name"], GARE_BOX), [a("Jens Albrecht", f"j.albrecht@{s['email_dominio']}")],
            "Request: EU Declaration of Conformity - knee arthroscopy drape kit STX-K-ARK (tender)", M.when("2026-11-26", 11, 8),
            ("Dear Mr Albrecht,\n\nfor a public tender in Italy (deadline 18 December 2026) we need the EU Declaration of "
             "Conformity under Regulation (EU) 2017/745 for the knee arthroscopy drape kit (REF STX-K-ARK). Our file only "
             "contains the declarations for the universal drapes, the laparotomy kit and the gowns.\n\nCould you please send it "
             "by 4 December?\n\nMany thanks and best regards,\n\n" + firma("mv06", "en", box=GARE_BOX)),
            cc=[QUAL], hecho="H08", tipo="gara", gara="G7")
    # DGUE to sign
    deliver(a(CHIARA["name"], GARE_BOX), [a(ALESSANDRO["name"], ALESSANDRO["email"])], "DGUE gara cateteri periferici AUSL Val d'Enza da firmare",
            M.when("2026-11-30", 16, 12),
            ("Alessandro,\nil DGUE della gara Val d'Enza è compilato sulla piattaforma, manca solo la tua firma digitale. "
             "Quando rientri lo firmiamo insieme? La campionatura la prepariamo con Davide a inizio gennaio.\n\nChiara"), tipo="gara", gara="G8")


def noise():
    items = [
        (COM, ("Salone MedLogistica 2027", "newsletter@salonemedlogistica.it"), "Salone MedLogistica 2027: iscrizioni aperte per gli espositori", "2026-06-11"),
        (COM, ("Corsi FeDDiM", "corsi@feddim.it"), "Webinar: gli obblighi del distributore di dispositivi medici dopo il Reg. 2023/607", "2026-07-02"),
        (COM, ("Ufficio Fatture", "amministrazione@fatture-scadute-avviso.com"), "Fattura scaduta n. 88213 - pagamento immediato richiesto", "2026-07-28"),
        (COM, ("Toner & Ufficio", "offerte@tonerufficio-promo.it"), "Offerta toner -40% solo questa settimana", "2026-09-15"),
        (COM, ("Salone MedLogistica 2027", "newsletter@salonemedlogistica.it"), "Ultimi stand disponibili - Salone MedLogistica 2027", "2026-10-20"),
        (COM, ("Corsi FeDDiM", "corsi@feddim.it"), "Corso: tracciabilità UDI e registrazione nella banca dati", "2026-11-12"),
        (QUAL, ("Newsletter RegDM", "news@regdm-informa.it"), "RegDM Informa - novembre 2026: scadenze MDR e IVDR", "2026-11-03"),
        (QUAL, ("Newsletter RegDM", "news@regdm-informa.it"), "RegDM Informa - settembre 2026", "2026-09-04"),
        (AMM, ("Credito Felsineo", "comunicazioni@creditofelsineo.it"), "Aggiornamento condizioni servizi di home banking", "2026-08-03"),
        (AMM, ("Corriere Espresso", "tracking@notifiche-spedizioni.net"), "Il tuo pacco è in giacenza - conferma indirizzo", "2026-10-14"),
        (GARE_BOX, ("Bandi Sanità Alert", "alert@bandisanita-alert.it"), "Nuovi bandi: dispositivi medici - settimana 37", "2026-09-11"),
        (GARE_BOX, ("Bandi Sanità Alert", "alert@bandisanita-alert.it"), "Nuovi bandi: dispositivi medici - settimana 44", "2026-10-30"),
        (GARE_BOX, ("Bandi Sanità Alert", "alert@bandisanita-alert.it"), "Nuovi bandi: dispositivi medici - settimana 46", "2026-11-13"),
    ]
    texts = {
        "fatture-scadute": "Gentile cliente,\nrisulta non pagata la fattura n. 88213. Per evitare la sospensione del servizio "
                           "scarica il documento e procedi al pagamento entro 24 ore: http://fatture-scadute-avviso.com/pagamento\n",
        "default": "Per non ricevere più questa newsletter clicchi qui. Informativa privacy ai sensi del Reg. (UE) 2016/679.",
    }
    for box, (nm, mail), subj, d in items:
        body = texts["fatture-scadute"] if "scadute" in mail else (
            f"{subj}\n\nGentile utente,\nin questo numero trova aggiornamenti, eventi e opportunità del settore sanitario.\n\n" + texts["default"])
        deliver(a(nm, mail), [box], subj, M.when(d, R("nz", subj).randint(6, 20), R("nz2", subj).randint(0, 59)), body, tipo="ruido")


def run():
    MSGS.clear()
    clinic_orders()
    commercial_misc()
    quality_mail()
    admin_mail()
    tenders_mail()
    noise()
    msgs = MSGS
    if sample():
        keep, seen = [], set()
        for m in msgs:
            k = (m["box"], m["meta"].get("tipo"))
            if k not in seen:
                seen.add(k)
                keep.append(m)
        msgs = keep
    boxes = {}
    for m in msgs:
        key = (m["box"], m["folder"])
        if key not in boxes:
            boxes[key] = M.Box(OUTLOOK, BOXES[m["box"]], m["folder"], system="Outlook", owner=BOXES[m["box"]])
        data = M.message(m["frm"], m["to"], m["subject"], m["date"], m["body"], cc=m["cc"], attachments=m["atts"], msg_id=m["mid"],
                         in_reply_to=m["irt"], references=m["irt"])
        meta = dict(m["meta"])
        meta.update(da=m["frm"], a="|".join(m["to"]), cc="|".join(m["cc"]), oggetto=m["subject"],
                    allegati="|".join(x[0] for x in m["atts"]), message_id=m["mid"])
        boxes[key].add(m["date"], m["subject"], data, **meta)
    return sum(b.write() for b in boxes.values())
