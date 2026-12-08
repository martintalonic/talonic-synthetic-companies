"""Correo - PEC: Medivalle's certified mailbox, as the provider's webmail exports it (one .eml per message).

Posta in arrivo: transport envelopes 'POSTA CERTIFICATA: ...' (daticert.xml + postacert.eml + smime.p7s) and the
acceptance/delivery receipts of what Medivalle sent. Posta inviata: the messages Medivalle sent.
Contents: tender clarifications, the G4 price-revision exchange, the rejection of an invoice, the FSCA and recall notices
to customers, payment reminders, a request for updated CE certificates, provider notices."""
from collections import defaultdict
from decimal import Decimal

from .base import (PEC, PEC_ADDR, CLI, SUP, GARE, CTR, INV, INV_BY, OPENING, INC, APPL, FSCA, FSCA_CLI, CERT, DOC, P,
                   ALESSANDRO, GIULIA, CHIARA, ELENA, RAGIONE, SEDE, TEL, dd, dec, d_it, eur, m2, sample, R, LOT, ART,
                   SUMMARY)
from .base import BANK1
from comun import fmt_iban
from . import mailx as M

BOX = "medivalle@pec.medivalle-forniture.it"
FIRMA_AMM = (f"{GIULIA['name']}\nResponsabile Amministrazione e Finanza\n{RAGIONE}\n{SEDE['indirizzo']} - {SEDE['cap']} "
             f"{SEDE['comune']} (BO)\nTel. {TEL}\nPEC {PEC_ADDR}")
FIRMA_QUAL = (f"{ELENA['name']}\nResponsabile Qualità e Regolatorio - Persona responsabile del rispetto della normativa\n"
              f"{RAGIONE}\nTel. {TEL} - qualita@medivalle-forniture.it\nPEC {PEC_ADDR}")
FIRMA_GARE = (f"{CHIARA['name']}\nResponsabile Ufficio Gare\n{RAGIONE}\nTel. {TEL} - gare@medivalle-forniture.it\nPEC {PEC_ADDR}")


def _lot_cig(gara, lot):
    for c in CTR.values():
        if c["gara"] == gara and c["lotto"] == lot and c["cliente"] == GARE[gara]["ente"]:
            return c["cig"]
    return ""


def _open_lot_cig(gara, lot="1"):
    from .base import GLOT
    for g in GLOT:
        if g["gara"] == gara and g["lotto"] == lot:
            return g["cig"]
    return ""


def overdue(cu, day):
    """Invoices of a customer past due and unpaid at a date (from the truth)."""
    incd = {i["id"]: i for i in INC}
    paid = defaultdict(lambda: Decimal("0"))
    for a in APPL:
        i = incd[a["incasso"]]
        if i["esito"] == "pagato" and dd(i["data"]) <= day:
            paid[a["fattura"]] += dec(a["importo"])
    out_ = []
    for o in OPENING:
        if o["cliente"] == cu and dd(o["scadenza"]) < day and paid[o["id"]] < dec(o["da_incassare"]):
            out_.append((o["numero"], o["data"], o["scadenza"], dec(o["da_incassare"]) - paid[o["id"]]))
    for i in INV:
        if i["cliente"] != cu or i["tipo_documento"] == "TD04" or i["stato_sdi"] == "scartata" or i["esito"] == "rifiutata":
            continue
        if dd(i["scadenza"]) < day and dd(i["data"]) < day and paid[i["id"]] < dec(i["da_incassare"]):
            out_.append((i["numero"], i["data"], i["scadenza"], dec(i["da_incassare"]) - paid[i["id"]]))
    return sorted(out_, key=lambda x: x[1])


def _pa_name(cu):
    return CLI[cu]["ragione_sociale"]


def build():
    """List of PEC messages: dict(kind='in'|'out', frm, to, subject, date, body, atts, meta)."""
    msgs = []

    def incoming(frm_pec, frm_name, subject, d, body, atts=(), **meta):
        msgs.append(dict(kind="in", frm=frm_pec, frm_name=frm_name, to=[BOX], subject=subject, date=d, body=body,
                         atts=list(atts), meta=meta))

    def outgoing(to, subject, d, body, atts=(), **meta):
        msgs.append(dict(kind="out", frm=BOX, frm_name=RAGIONE, to=to, subject=subject, date=d, body=body, atts=list(atts),
                         meta=meta))

    g4 = GARE["G4"]
    cig_g4 = _lot_cig("G4", "1")
    p03 = CLI["P03"]
    # --- O1: price revision request (H02)
    outgoing([p03["pec"]], f"Contratto di fornitura suturatrici meccaniche Lotto 1 - CIG {cig_g4} - Istanza di revisione prezzi "
             "ai sensi dell'art. 60 D.Lgs. 36/2023", M.when("2026-06-18", 11, 42),
             f"Spett.le {p03['ragione_sociale']}\nUO Acquisizione Beni e Servizi\nalla c.a. della {p03['contatto']}, RUP\n\n"
             f"Oggetto: contratto di fornitura triennale di suturatrici meccaniche lineari e circolari e relative ricariche - "
             f"Lotto 1 - CIG {cig_g4}. Istanza di revisione dei prezzi.\n\nCon la presente si trasmette, in allegato, l'istanza "
             "di revisione dei prezzi contrattuali relativa agli articoli del Lotto 1, a seguito dell'incremento dei costi di "
             "produzione comunicato dal fabbricante con decorrenza 1° settembre 2026.\n\nRestiamo a disposizione per ogni "
             f"chiarimento e porgiamo distinti saluti.\n\n{ALESSANDRO['name']}\nAmministratore Delegato\n{RAGIONE}",
             [("Istanza revisione prezzi Lotto 1 suturatrici.pdf", ("gare", "revisione_richiesta_bytes"))], hecho="H02", tipo="revisione_prezzi")
    # --- I3: rejection (H03)
    incoming(p03["pec"], "Protocollo generale AUSL Pianura Estense", f"Riscontro istanza di revisione prezzi - Lotto 1 suturatrici "
             f"meccaniche - CIG {cig_g4} - Medivalle Forniture Medicali S.r.l.", M.when("2026-09-22", 15, 7),
             "Si trasmette in allegato la nota a firma del Responsabile Unico del Progetto relativa all'oggetto.\n\n"
             "Protocollo n. 0071482 del 22/09/2026\n\nAzienda USL Pianura Estense - Protocollo generale\n"
             "Messaggio generato automaticamente dal sistema di protocollo informatico. Non rispondere a questo indirizzo.",
             [("Prot_0071482_2026_nota.pdf", ("gare", "revisione_rigetto_bytes"))], hecho="H03", tipo="revisione_prezzi")
    # --- I2 / O2: Santa Viviana rejects 313/PA
    p07 = CLI["P07"]
    rej = INV_BY[next(i["id"] for i in INV if i["esito"] == "rifiutata")]
    nc = next(i for i in INV if i["tipo_documento"] == "TD04" and i["fattura_collegata"] == rej["id"])
    newi = next(i for i in INV if i["tipo_documento"] == "TD01" and i["fattura_collegata"] == rej["id"])
    incoming(p07["pec"], "Azienda Ospedaliera Santa Viviana - Bilancio e Contabilità",
             f"Rifiuto fattura elettronica n. {rej['numero']} del {d_it(rej['data'])} - {RAGIONE}", M.when("2026-09-14", 10, 3),
             f"Spett.le {RAGIONE},\n\nsi comunica che la fattura in oggetto (identificativo SdI {rej['id_sdi']}) è stata rifiutata "
             "tramite il Sistema di Interscambio in quanto priva del riferimento all'ordine elettronico emesso tramite il Nodo "
             "di Smistamento degli Ordini (NSO), obbligatorio ai sensi della normativa regionale e delle condizioni contrattuali.\n\n"
             f"Si invita a emettere nota di credito a storno totale e una nuova fattura riportando nel blocco "
             f"DatiOrdineAcquisto l'identificativo dell'ordine {rej['rif_ordine_cliente']} e il CIG {rej['cig']}.\n\n"
             "Distinti saluti\n\nUO Bilancio e Contabilità\nUfficio Liquidazione Fatture Passive\nAzienda Ospedaliera Santa Viviana - Parma",
             tipo="rifiuto_fattura")
    outgoing([p07["pec"]], f"R: Rifiuto fattura elettronica n. {rej['numero']} del {d_it(rej['data'])} - nota di credito e nuova fattura",
             M.when(nc["data"], 16, 20),
             f"Spett.le Azienda Ospedaliera Santa Viviana\nUO Bilancio e Contabilità\n\nin riscontro alla Vostra comunicazione "
             f"del 14/09/2026, Vi informiamo di aver emesso in data {d_it(nc['data'])} la nota di credito n. {nc['numero']} a "
             f"storno totale della fattura n. {rej['numero']} e la nuova fattura n. {newi['numero']} di pari importo "
             f"(€ {eur(newi['totale'], sign=False)} IVA compresa, scissione dei pagamenti), che riporta il riferimento "
             f"all'ordine NSO {rej['rif_ordine_cliente']} e il CIG {rej['cig']}.\n\nEntrambi i documenti sono stati "
             f"trasmessi tramite SdI.\n\nCordiali saluti\n\n{FIRMA_AMM}", tipo="rifiuto_fattura")
    # --- FSCA: Valtrebbia notice by PEC (rev. 1) and Elena's notices to customers
    fs = FSCA["FSCA-VT-2026-07"]
    v = SUP["M01"]
    lots = fs["lotti"].split("|")
    incoming("valtrebbia@pec.valtrebbia-biomedica.it", "Valtrebbia Biomedica S.p.A.",
             "AVVISO DI SICUREZZA URGENTE - FSCA-VT-2026-07 - Catetere venoso centrale 3 lumi 7 Fr 20 cm (REF VT-CV3-7020)",
             M.when("2026-10-13", 17, 52),
             f"Gentile Distributore,\n\ncon la presente trasmettiamo l'Avviso di sicurezza (Field Safety Notice) relativo "
             f"all'azione correttiva di sicurezza FSCA-VT-2026-07, già notificata all'Autorità competente.\n\nVi chiediamo di:\n"
             "1. verificare le giacenze dei lotti indicati nell'avviso e porli immediatamente in quarantena;\n"
             "2. inoltrare l'avviso a tutti i clienti che hanno ricevuto i lotti interessati;\n"
             "3. restituirci il modulo di riscontro compilato entro il 30/10/2026.\n\n"
             f"Per qualsiasi informazione: {v['qualita']} - Regulatory Affairs Manager - tel. +39 0523 418 220.\n\n"
             f"Valtrebbia Biomedica S.p.A.\nQuality Assurance & Regulatory Affairs",
             [("FSN_FSCA-VT-2026-07_rev1.pdf", ("qualita", "fsca_notice_bytes", "FSCA-VT-2026-07", 1))], hecho="H05",
             tipo="fsca", allegato_versione="rev. 1")
    for fc in FSCA_CLI:
        if fc["avviso"] != "FSCA-VT-2026-07" or fc["comunicato"] != "true":
            continue
        cu = fc["cliente"]
        c = CLI[cu]
        outgoing([c["pec"]], f"Avviso di sicurezza FSCA-VT-2026-07 - CVC 3 lumi Valtrebbia - lotti forniti a {c['nickname']}",
                 M.when("2026-10-15", 9, 10 + list(CLI).index(cu) % 40),
                 f"Spett.le {c['ragione_sociale']}\nalla c.a. di {c['contatto']} - {c['ruolo_contatto']}\n\nVi trasmettiamo "
                 f"l'Avviso di sicurezza emesso dal fabbricante Valtrebbia Biomedica S.p.A. relativo al dispositivo "
                 f"\"Catetere venoso centrale 3 lumi 7 Fr 20 cm\" (REF VT-CV3-7020, ns. codice MV-CVC-0715).\n\nDai nostri "
                 f"registri di tracciabilità risultano consegnati alla Vostra struttura i seguenti lotti interessati: "
                 f"{', '.join(fc['lotti'].split('|'))} (DDT {', '.join(x.split('-')[1] for x in fc['ddt'].split('|'))}).\n\n"
                 "Vi preghiamo di verificare le giacenze, porre in quarantena le unità non utilizzate e restituirci il modulo "
                 "di riscontro allegato all'avviso, compilato e firmato, entro il 27/10/2026. Provvederemo al ritiro e alla "
                 f"sostituzione delle unità senza alcun onere.\n\nCordiali saluti\n\n{FIRMA_QUAL}",
                 [(f"Comunicazione FSCA-VT-2026-07 {c['nickname']}.pdf", ("qualita", "fsca_customer_letter_bytes", "FSCA-VT-2026-07", cu)),
                  ("FSN_FSCA-VT-2026-07_rev1.pdf", ("qualita", "fsca_notice_bytes", "FSCA-VT-2026-07", 1))],
                 tipo="fsca_cliente", cliente=cu)
    # --- recall notices
    rc = FSCA["RICH-KW-2026-03"]
    for k, fc in enumerate([x for x in FSCA_CLI if x["avviso"] == "RICH-KW-2026-03" and x["comunicato"] == "true"]):
        cu = fc["cliente"]
        c = CLI[cu]
        if not c["pec"]:
            continue
        outgoing([c["pec"]], f"RICHIAMO DI LOTTO - Medicazione in schiuma con bordo 10x10 Kessler - lotto {rc['lotti']}",
                 M.when("2026-11-10", 9 + k // 8, 5 + (k % 8) * 6),
                 f"Spett.le {c['ragione_sociale']}\n\nVi informiamo che il fabbricante Kessler Wundversorgung GmbH ha disposto "
                 f"il richiamo volontario del lotto {rc['lotti']} del dispositivo \"Medicazione in schiuma di poliuretano adesiva "
                 f"con bordo 10 x 10 cm\" (REF KW-PUB-1010, ns. codice MV-MED-SC10), per un difetto di saldatura di una parte "
                 f"delle buste che non consente di garantire la sterilità.\n\nRisultano consegnate alla Vostra struttura "
                 f"{M.D.num(fc['qta_consegnata'], 0)} unità del lotto (DDT {', '.join(x.split('-')[1] for x in fc['ddt'].split('|'))}). "
                 "Vi chiediamo di sospenderne immediatamente l'utilizzo e di contattare il nostro customer service per "
                 "concordare il ritiro delle unità residue, che verranno accreditate con nota di credito.\n\nIn allegato la "
                 f"comunicazione del fabbricante (traduzione italiana) e la nostra lettera.\n\nCordiali saluti\n\n{FIRMA_QUAL}",
                 [(f"Richiamo lotto {rc['lotti']} - {c['nickname']}.pdf", ("qualita", "fsca_customer_letter_bytes", "RICH-KW-2026-03", cu)),
                  ("Kessler Rueckruf - traduzione IT.pdf", ("qualita", "recall_letter_bytes", "it"))],
                 tipo="richiamo_cliente", cliente=cu)
    # --- I5 / O4: Villa Aldrovandi asks for updated certificates; Elena sends what is on file (H09)
    p05 = CLI["P05"]
    incoming(p05["pec"], "IRCCS Istituto Ortopedico Villa Aldrovandi - Farmacia",
             "Fornitura mezzi di osteosintesi Lotti 4 e 5 - richiesta aggiornamento certificazioni CE", M.when("2026-10-20", 12, 31),
             f"Spett.le {RAGIONE},\n\nnell'ambito delle verifiche periodiche sui dispositivi impiantabili in fornitura (contratto "
             f"Lotti 4 e 5, CIG {_lot_cig('G2', '4')} e {_lot_cig('G2', '5')}), si chiede di trasmettere copia dei certificati CE "
             "in corso di validità rilasciati dall'Organismo Notificato e delle dichiarazioni di conformità UE aggiornate per "
             "tutte le referenze fornite.\n\nSi resta in attesa di riscontro entro 10 giorni.\n\nDott.ssa Elisa Monari\n"
             "Farmacista dirigente - Dispositivi impiantabili\nIRCCS Istituto Ortopedico Villa Aldrovandi", tipo="richiesta_certificati")
    outgoing([p05["pec"]], "R: Fornitura mezzi di osteosintesi Lotti 4 e 5 - richiesta aggiornamento certificazioni CE",
             M.when("2026-10-22", 14, 48),
             f"Gentile Dott.ssa Monari,\n\nin riscontro alla Vostra richiesta del 20/10/2026 trasmettiamo in allegato i "
             f"certificati CE rilasciati da CertiMed Europa S.r.l. (Organismo Notificato n. 2981) per le viti ({CERT['CRT-03']['numero']}) "
             f"e per le placche ({CERT['CRT-04']['numero']}) del fabbricante Orthelia Implants S.r.l., e le relative dichiarazioni "
             "di conformità UE.\n\nCordiali saluti\n\n" + FIRMA_QUAL,
             [(f"Certificato {CERT['CRT-03']['numero']}.pdf", ("qualita", "cert_pdf_bytes", "CRT-03")),
              (f"Certificato {CERT['CRT-04']['numero']}.pdf", ("qualita", "cert_pdf_bytes", "CRT-04")),
              ("DoC viti Orthelia.pdf", ("qualita", "doc_pdf_bytes", "DOC-04")),
              ("DoC placche Orthelia.pdf", ("qualita", "doc_pdf_bytes", "DOC-05"))], hecho="H09", tipo="richiesta_certificati")
    # --- tender clarifications
    p08, p06 = CLI["P08"], CLI["P06"]
    g8, g7 = GARE["G8"], GARE["G7"]
    incoming(p08["pec"], "AUSL Val d'Enza - Servizio Acquisti", f"Procedura aperta per la fornitura triennale di cateteri venosi periferici "
             f"di sicurezza - CIG {_open_lot_cig('G8')} - Pubblicazione chiarimenti n. 1", M.when("2026-11-20", 13, 12),
             "Si comunica che sulla piattaforma telematica di negoziazione, nella sezione \"Chiarimenti\" della procedura in "
             "oggetto, sono state pubblicate le risposte ai quesiti pervenuti (chiarimenti n. 1), che si trasmettono anche in "
             "allegato alla presente.\n\nIl Responsabile Unico del Progetto\nDott.ssa Giovanna Tirelli",
             [("Chiarimenti_n1_CVP.pdf", ("gare", "chiarimenti_bytes", "G8", 1, 1))], tipo="gara", gara="G8")
    incoming(p06["pec"], "AUSL Romagna Costiera - UO Acquisti", f"Gara teli e camici chirurgici sterili - CIG {_open_lot_cig('G7', '3')} - "
             "Chiarimenti n. 1", M.when("2026-11-27", 10, 44),
             "Con la presente si trasmettono le risposte ai quesiti pervenuti entro il termine del 20/11/2026, pubblicate sulla "
             "piattaforma telematica. Si ricorda che il termine per la presentazione delle offerte resta fissato alle ore 12:00 "
             "del 18/12/2026.\n\nIl RUP\nDott. Andrea Pasini",
             [("Chiarimenti n. 1 - teli e camici.pdf", ("gare", "chiarimenti_bytes", "G7", 1, 1))], tipo="gara", gara="G7")
    incoming(p08["pec"], "AUSL Val d'Enza - Servizio Acquisti", f"Procedura aperta per la fornitura triennale di cateteri venosi periferici "
             f"di sicurezza - CIG {_open_lot_cig('G8')} - Chiarimenti n. 2 e comunicazione", M.when("2026-12-02", 11, 24),
             "Si trasmette in allegato il documento \"Chiarimenti n. 2\", pubblicato in data odierna sulla piattaforma telematica "
             "di negoziazione, che costituisce parte integrante della documentazione di gara.\n\nIl Responsabile Unico del "
             "Progetto\nDott.ssa Giovanna Tirelli",
             [("Chiarimenti_n2_CVP.pdf", ("gare", "chiarimenti_bytes", "G8", 2, 2))], hecho="H06", tipo="gara", gara="G8",
             allegato_versione="v2")
    # --- payment reminders (interessi moratori, D.Lgs. 231/2002) and the unpaid Ri.Ba.
    for cu, d, k in (("P03", "2026-10-08", 1), ("P09", "2026-11-06", 1), ("P03", "2026-11-25", 2)):
        c = CLI[cu]
        items = overdue(cu, dd(d))
        if not items:
            continue
        tot = m2(sum(x[3] for x in items))
        lines = "\n".join(f"- fattura n. {n} del {d_it(dt_)}, scaduta il {d_it(sc)}: € {eur(a, sign=False)}" for n, dt_, sc, a in items)
        outgoing([c["pec"]], f"{'Sollecito' if k == 1 else 'Secondo sollecito'} di pagamento fatture scadute - {RAGIONE}",
                 M.when(d, 10, 15 + k),
                 f"Spett.le {c['ragione_sociale']}\nServizio Bilancio e Contabilità\n\nDalle nostre registrazioni risultano a "
                 f"tutt'oggi non pagate le seguenti fatture, già scadute (importi al netto dell'IVA versata da Codesta Azienda in "
                 f"regime di scissione dei pagamenti):\n\n{lines}\n\nper un totale di € {eur(tot, sign=False)}.\n\n"
                 "Vi chiediamo di provvedere al pagamento entro 15 giorni dal ricevimento della presente. In mancanza, ci vedremo "
                 "costretti ad applicare gli interessi moratori previsti dal D.Lgs. 231/2002 e a tutelare le nostre ragioni nelle "
                 "sedi opportune.\n\n" + ("Facciamo seguito al nostro sollecito del 08/10/2026, rimasto senza riscontro.\n\n" if k == 2 else "")
                 + f"Distinti saluti\n\n{FIRMA_AMM}", tipo="sollecito", cliente=cu, importo=str(tot), fatture="|".join(x[0] for x in items))
    c07 = CLI["C07"]
    ins = next(i for i in INC if i["esito"] == "insoluto")
    inv_ins = next(a["fattura"] for a in APPL if a["incasso"] == ins["id"])
    outgoing([c07["pec"]], f"Ri.Ba. insoluta - fattura n. {INV_BY[inv_ins]['numero']} - richiesta di pagamento", M.when("2026-10-07", 11, 3),
             f"Spett.le {c07['ragione_sociale']}\nalla c.a. della sig.ra {c07['contatto']}\n\nLa nostra banca ci ha comunicato "
             f"che la ricevuta bancaria con scadenza {d_it(INV_BY[inv_ins]['scadenza'])}, relativa alla fattura n. "
             f"{INV_BY[inv_ins]['numero']} del {d_it(INV_BY[inv_ins]['data'])} di € {eur(INV_BY[inv_ins]['totale'], sign=False)}, "
             "è stata richiamata insoluta.\n\nVi chiediamo di provvedere al pagamento tramite bonifico bancario sulle coordinate "
             f"IBAN {fmt_iban(BANK1['iban'])} ({BANK1['nome']}), "
             "maggiorato delle spese di insoluto di € 7,50, entro il 20/10/2026.\n\nCordiali saluti\n\n" + FIRMA_AMM,
             tipo="sollecito", cliente="C07")
    # --- provider notices and a newsletter (noise)
    incoming("comunicazioni@pec.certimail-emilia.it", "Certimail Emilia - Servizio clienti",
             "Comunicazione di servizio: manutenzione programmata dei sistemi PEC", M.when("2026-07-09", 8, 1),
             "Gentile Cliente,\n\nLa informiamo che nella notte tra sabato 18 e domenica 19 luglio 2026, dalle ore 23:00 alle "
             "ore 05:00, saranno eseguiti interventi di manutenzione programmata. Durante la finestra di intervento l'accesso "
             "alla webmail potrebbe essere temporaneamente non disponibile; i messaggi in arrivo saranno comunque accodati e "
             "consegnati al termine delle attività.\n\nCertimail Emilia S.r.l. - Gestore di posta elettronica certificata",
             tipo="ruido")
    incoming("comunicazioni@pec.certimail-emilia.it", "Certimail Emilia - Servizio clienti",
             f"Avviso: la casella {BOX} ha raggiunto l'85% dello spazio disponibile", M.when("2026-10-02", 6, 30),
             f"Gentile Cliente,\n\nla casella di posta elettronica certificata {BOX} ha raggiunto l'85% dello spazio "
             "disponibile (2,55 GB su 3 GB). Al raggiungimento del limite i nuovi messaggi non potranno essere consegnati e il "
             "mittente riceverà un avviso di mancata consegna.\n\nPuò liberare spazio archiviando i messaggi o acquistare "
             "spazio aggiuntivo dalla sua area clienti.\n\nCertimail Emilia S.r.l.", tipo="ruido")
    incoming("segreteria@pec.feddim.it", "FeDDiM - Federazione Distributori Dispositivi Medici",
             "Circolare n. 14/2026 - obblighi dei distributori: verifica dei certificati e registrazione nella banca dati",
             M.when("2026-11-16", 9, 30),
             "Ai Soci\n\nSi trasmette la circolare n. 14/2026 con il riepilogo degli obblighi a carico dei distributori di "
             "dispositivi medici ai sensi dell'art. 14 del Regolamento (UE) 2017/745: verifica della marcatura CE e della "
             "dichiarazione di conformità, verifica della validità del certificato rilasciato dall'Organismo Notificato, "
             "conservazione dei dati di tracciabilità e collaborazione con i fabbricanti nelle azioni correttive.\n\n"
             "Si ricorda inoltre il termine del 31/12/2028 per i dispositivi di classe IIa e I sterile in regime transitorio "
             "ai sensi del Regolamento (UE) 2023/607.\n\nLa Segreteria", tipo="ruido")
    return msgs


def _att_bytes(spec):
    return M.att(spec[0], spec[1], *spec[2:])


def run():
    msgs = build()
    if sample():
        keep, seen = [], set()
        for m in msgs:
            k = (m["kind"], m["meta"].get("tipo"))
            if k not in seen:
                seen.add(k)
                keep.append(m)
        msgs = keep
    inbox = M.Box(PEC, BOX, "Posta in arrivo", system="PEC", owner=BOX)
    sent = M.Box(PEC, BOX, "Posta inviata", system="PEC", owner=BOX)
    for m in msgs:
        atts = [(fn, _att_bytes(spec)) for fn, spec in m["atts"]]
        frm = M.addr(m["frm_name"], m["frm"])
        dom = m["frm"].split("@")[1]
        mid = M.msgid(dom, m["subject"], m["date"].isoformat(), ",".join(m["to"]))
        orig = M.message(frm, m["to"], m["subject"], m["date"], m["body"], attachments=atts, msg_id=mid,
                         headers={"X-Mailer": "Webmail PEC"} if m["kind"] == "out" else {"X-Mailer": "Protocollo informatico"})
        meta = {k: v for k, v in m["meta"].items()}
        meta.update(da=m["frm"], a="|".join(m["to"]), oggetto=m["subject"], allegati="|".join(a[0] for a in m["atts"]),
                    message_id=mid)
        if m["kind"] == "in":
            d = m["date"]
            env, ident = M.pec_envelope(orig, m["frm"], m["to"], m["subject"], d, mid)
            inbox.add(d, "POSTA CERTIFICATA: " + m["subject"], env, busta="posta-certificata", **meta)
        else:
            sent.add(m["date"], m["subject"], orig, busta="", **meta)
            for subj, d, data in M.pec_receipts(orig, BOX, m["to"], m["subject"], m["date"], mid):
                inbox.add(d, subj, data, busta=subj.split(":")[0].lower(), **meta)
    return inbox.write() + sent.write()
