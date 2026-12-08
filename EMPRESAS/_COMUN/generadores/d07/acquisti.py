"""Medivalle (07): purchasing, sales price lists and payroll summaries on the file server.

- Acquisti/Contratti di distribuzione: one agreement per manufacturer (Italian for M01-M03, English for M04-M08),
  10-12 pages, signed before 2026; some are scans of the paper copy.
- Acquisti/Listini fornitori/Listino acquisti 2026.xlsx (purchase prices from articoli.csv).
- Commerciale/Listino prezzi 2026.xlsx and Condizioni clienti privati 2026.xlsx.
- Amministrazione/Personale/Costo del personale <mese aaaa>.xlsx, as sent by the payroll consultant (HR only).
"""
import datetime as dt
import os
from decimal import Decimal
from xml.sax.saxutils import escape

from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Spacer, PageBreak, CondPageBreak, Table

from .base import (D, SRV, out, REG, pick, R, rows, dd, dec, m2, CLI, ART, SUP, NB, CERT, EMP, P, RAGIONE, PIVA, SEDE_TXT,
                   PEC_ADDR, TEL, REA, CAPITALE, ALESSANDRO, ROBERTO, ELENA, VALENTINA, PAYROLL, d_it, d_long, d_en, eur,
                   num_it, price_it, mese, sample, MESI, MONTHS_EN)

mm = D.mm
CF_LR = EMP.get("legale_rappresentante_cf", "")


def _styles(font="Times", size=10.9):
    S = D.styles(size, font)
    S["j"] = ParagraphStyle("aj", parent=S["j"], fontSize=size, leading=size * 1.42, spaceAfter=4, alignment=TA_JUSTIFY)
    S["li"] = ParagraphStyle("ali", parent=S["j"], leftIndent=8 * mm, firstLineIndent=-4 * mm, spaceAfter=2)
    S["art"] = ParagraphStyle("aart", parent=S["j"], fontName=S["_bold"], spaceBefore=6, spaceAfter=3, keepWithNext=1)
    S["tit"] = ParagraphStyle("atit", parent=S["j"], fontName=S["_bold"], fontSize=size + 3.5, leading=(size + 3.5) * 1.3,
                              alignment=TA_CENTER, spaceAfter=4)
    S["c"] = ParagraphStyle("ac", parent=S["j"], alignment=TA_CENTER)
    return S


ST = _styles()


def esc(s):
    return escape(D.safe(str(s)))


def J(t, st="j"):
    return D.P(t, st, ST, markup=True)


# signing data per manufacturer: date signed, who signs for the manufacturer, territory exclusivity, minimum annual purchase
AGR = {
    "M01": dict(date="2019-02-11", signer=("Dott. Carlo Bersani", "Amministratore Delegato"), excl=True, min_eur=1_800_000, term=5),
    "M02": dict(date="2021-03-22", signer=("Ing. Massimo Gavioli", "Presidente del Consiglio di Amministrazione"), excl=True, min_eur=1_200_000, term=5),
    "M03": dict(date="2018-11-05", signer=("Gianluca Arnoldi", "Amministratore Unico"), excl=False, min_eur=350_000, term=4),
    "M04": dict(date="2020-09-14", signer=("Dr. Henrik Steffensen", "Geschäftsführer / Managing Director"), excl=True, min_eur=900_000, term=5),
    "M05": dict(date="2022-01-24", signer=("Dr. Wolfgang Kessler", "Geschäftsführer / Managing Director"), excl=True, min_eur=750_000, term=4),
    "M06": dict(date="2021-06-07", signer=("Andreas Lindauer", "Geschäftsführer / Managing Director"), excl=False, min_eur=200_000, term=3),
    "M07": dict(date="2022-04-04", signer=("Siobhán Nolan", "Director, Haverford Surgical Europe Ltd"), excl=True, min_eur=1_500_000, term=5),
    "M08": dict(date="2023-02-20", signer=("Lars Mikkelsen", "CEO"), excl=True, min_eur=600_000, term=4),
}
SCANNED = {"M01", "M03", "M06"}
REGIONS = "Emilia-Romagna"
OTHER = "Lombardia (province di Mantova e Cremona), Veneto (provincia di Rovigo) e Marche (provincia di Pesaro e Urbino)"


def items_of(mfr):
    return [a for a in ART.values() if a["fabbricante"] == mfr]


def certs_of(mfr):
    return [c for c in CERT.values() if c["fabbricante"] == mfr]


def nb_name(c):
    n = NB[c["organismo"]]
    return f"{n['nome']} (NB {n['numero']})"


def annex_table(mfr, en):
    hdr = (["Medivalle code", "Manufacturer REF", "Description", "Class", "UDI-DI", "Pack"] if en else
           ["Codice Medivalle", "REF fabbricante", "Descrizione", "Classe", "UDI-DI", "Conf."])
    rows_ = [hdr] + [[a["code"], a["ref"], a["descrizione"], a["classe"], a["udi_di"], a["confezione"]] for a in items_of(mfr)]
    return D.table(rows_, [26 * mm, 26 * mm, 72 * mm, 12 * mm, 28 * mm, 10 * mm], right=(5,), font_size=7.4, S=ST)


def _parties_it(s, a):
    return [J(f"<b>{esc(s['ragione_sociale'])}</b>, con sede legale in {esc(s['indirizzo'])}, {esc(s['cap'])} {esc(s['citta'])}, "
              f"P.IVA {s['partita_iva'][2:]}, in persona del legale rappresentante pro tempore {esc(a['signer'][0])}, "
              f"{esc(a['signer'][1])} (di seguito il «Fabbricante»);"),
            J("<b>e</b>", "c"),
            J(f"<b>{esc(RAGIONE)}</b>, con sede legale in {esc(SEDE_TXT)}, C.F. e P.IVA {PIVA}, REA {REA}, capitale sociale "
              f"€ {D.num(CAPITALE)} i.v., in persona dell'Amministratore Delegato {esc(ALESSANDRO['name'])} (di seguito il "
              f"«Distributore»);"),
            J("di seguito, congiuntamente, le «Parti»."),
            J("<b>PREMESSO CHE</b>", "c"),
            J("a) il Fabbricante progetta, produce e immette sul mercato con il proprio nome i dispositivi medici elencati "
              "nell'Allegato A, marcati CE ai sensi della normativa applicabile;", "li"),
            J("b) il Distributore svolge attività di commercio all'ingrosso e distribuzione di dispositivi medici nei confronti "
              "di aziende sanitarie pubbliche e strutture sanitarie private, dispone di un magazzino idoneo alla conservazione "
              "dei dispositivi e di un sistema di gestione della qualità certificato ISO 9001 e ISO 13485;", "li"),
            J("c) le Parti intendono disciplinare i termini e le condizioni della distribuzione dei Prodotti nel Territorio, nel "
              "rispetto del Regolamento (UE) 2017/745 (MDR) e della normativa nazionale di attuazione;", "li"),
            J("<b>TUTTO CIÒ PREMESSO SI CONVIENE E SI STIPULA QUANTO SEGUE</b>", "c")]


def _parties_en(s, a):
    return [J(f"<b>{esc(s['ragione_sociale'])}</b>, a company incorporated under the laws of "
              f"{ {'DE': 'Germany', 'IE': 'Ireland', 'DK': 'Denmark'}[s['paese']] }, with registered office at "
              f"{esc(s['indirizzo'])}, {esc(s['cap'])} {esc(s['citta'])}, VAT No. {s['partita_iva']}, represented by "
              f"{esc(a['signer'][0])}, {esc(a['signer'][1])} (the \"Supplier\")"
              + (f", acting also on behalf of the legal manufacturer {esc(s['fabbricante_legale'])} (the \"Manufacturer\")"
                 if s["fabbricante_legale"] else "") + ";"),
            J("<b>and</b>", "c"),
            J(f"<b>{esc(RAGIONE)}</b>, a limited liability company incorporated under the laws of Italy, with registered office "
              f"at {esc(SEDE_TXT)}, Italy, tax code and VAT No. IT{PIVA}, Bologna company register REA {REA}, represented by its "
              f"Managing Director {esc(ALESSANDRO['name'])} (the \"Distributor\");"),
            J("(each a \"Party\" and together the \"Parties\")."),
            J("<b>WHEREAS</b>", "c"),
            J("(A) the Supplier markets in the European Union the medical devices listed in Annex A (the \"Products\"), which "
              "bear the CE marking in accordance with the applicable legislation;", "li"),
            J("(B) the Distributor is a wholesaler of medical devices supplying public health authorities and private "
              "healthcare facilities in Italy, operating a temperature-controlled warehouse and a quality management system "
              "certified to ISO 9001 and ISO 13485;", "li"),
            J("(C) the Parties wish to set out the terms on which the Distributor will distribute the Products in the "
              "Territory in compliance with Regulation (EU) 2017/745 (\"MDR\") and Italian law;", "li"),
            J("<b>NOW, THEREFORE, THE PARTIES AGREE AS FOLLOWS:</b>", "c")]


def _art(story, n, title, paras):
    story.append(CondPageBreak(22 * mm))
    story.append(J(f"{n}. {esc(title)}" if title[0].isupper() else title, "art"))
    k = 0
    for p in paras:
        if isinstance(p, tuple):
            story.append(J(p[1], "li"))
        else:
            k += 1
            story.append(J(f"{n}.{k} {p}"))


QA_ROWS_IT = [
    ("Mantenimento della marcatura CE e dei certificati", "R", "I"), ("Comunicazione di rinnovo, sospensione o scadenza dei certificati", "R", "I"),
    ("Dichiarazione di conformità UE e IFU in italiano", "R", "V"), ("Verifica marcatura CE, DoC, etichettatura e UDI prima della vendita", "I", "R"),
    ("Registrazione nel Repertorio DM / EUDAMED", "R", "V"), ("Condizioni di immagazzinamento e trasporto", "I", "R"),
    ("Registrazione lotto, scadenza e cliente per ogni consegna", "-", "R"), ("Gestione reclami dei clienti: raccolta", "I", "R"),
    ("Gestione reclami dei clienti: analisi e risposta", "R", "C"), ("Segnalazione incidenti gravi all'autorità competente", "R", "C"),
    ("Emissione FSN / FSCA e richiami", "R", "C"), ("Inoltro FSN ai clienti e raccolta riscontri (48 ore)", "C", "R"),
    ("Blocco e quarantena delle giacenze", "I", "R"), ("Ritiro e sostituzione dei prodotti", "R", "C"),
    ("Audit del sistema qualità del distributore", "R", "C"), ("Formazione del personale del distributore", "R", "C"),
    ("Conservazione documentazione di tracciabilità (10/15 anni)", "-", "R"), ("Materiale promozionale conforme all'art. 7 MDR", "R", "V")]
QA_ROWS_EN = [
    ("Maintaining CE marking and certificates", "R", "I"), ("Notice of certificate renewal, suspension or expiry", "R", "I"),
    ("EU declaration of conformity and Italian IFU", "R", "V"), ("Checking CE marking, DoC, labelling and UDI before supply", "I", "R"),
    ("Registration in the Italian database / EUDAMED", "R", "V"), ("Storage and transport conditions", "I", "R"),
    ("Recording lot, expiry and customer for each delivery", "-", "R"), ("Customer complaints: collection", "I", "R"),
    ("Customer complaints: investigation and reply", "R", "C"), ("Serious incident reporting to the competent authority", "R", "C"),
    ("Issuing FSN / FSCA and recalls", "R", "C"), ("Forwarding FSN to customers and collecting acknowledgements (48 h)", "C", "R"),
    ("Blocking and quarantining stock", "I", "R"), ("Retrieval and replacement of products", "R", "C"),
    ("Audit of the distributor's quality system", "R", "C"), ("Training of distributor staff", "R", "C"),
    ("Keeping traceability records (10/15 years)", "-", "R"), ("Promotional material compliant with Article 7 MDR", "R", "V")]


STER = {"M01": "EO", "M02": "R (raggi gamma)", "M03": "EO", "M04": "EO", "M05": "R (raggi gamma)", "M06": "-", "M07": "R (raggi gamma)",
        "M08": "EO"}


def storage_annex(code, en):
    hdr = (["Code", "REF", "Sterilisation", "Shelf life (months)", "Min. residual at delivery", "Storage"] if en else
           ["Codice", "REF", "Sterilizzazione", "Validità (mesi)", "Validità residua minima alla consegna", "Conservazione"])
    rs = [hdr]
    for a in items_of(code):
        st_ = STER[code] if a["sterile"] == "true" else ("non-sterile" if en else "non sterile")
        if en:
            st_ = st_.replace("raggi gamma", "gamma")
        rs.append([a["code"], a["ref"], st_, a["vita_utile_mesi"], "80%",
                   "5-30 °C, dry, away from light" if en else "5-30 °C, luogo asciutto, al riparo dalla luce"])
    head = ("ANNEX D - SHELF LIFE, STERILISATION AND STORAGE CONDITIONS" if en else
            "ALLEGATO D - VALIDITÀ, STERILIZZAZIONE E CONDIZIONI DI CONSERVAZIONE")
    note = ("EO = ethylene oxide; R = irradiation. Products shall be delivered on pallets not exceeding 1.6 m in height, with "
            "one lot per carton wherever possible, and with the delivery note quoting lot and expiry for every line." if en else
            "EO = ossido di etilene; R = irraggiamento. I Prodotti sono consegnati su pallet di altezza non superiore a 1,6 m, "
            "con un solo lotto per cartone ove possibile e con documento di trasporto che riporta lotto e scadenza per ogni riga.")
    return [PageBreak(), J(head, "tit"), D.table(rs, [27 * mm, 26 * mm, 24 * mm, 20 * mm, 30 * mm, 46 * mm], font_size=7.8, S=ST),
            Spacer(1, 3 * mm), J(note)]


def qa_annex(en):
    hdr = ["Activity", "Supplier", "Distributor"] if en else ["Attività", "Fabbricante", "Distributore"]
    rs = QA_ROWS_EN if en else QA_ROWS_IT
    t = D.table([hdr] + [list(r) for r in rs], [120 * mm, 25 * mm, 25 * mm], font_size=8.4, S=ST)
    leg = ("R = responsible, C = contributes, I = informed, V = verifies" if en else
           "R = responsabile, C = collabora, I = informato, V = verifica")
    return [PageBreak(), J("ANNEX C - QUALITY AGREEMENT (RESPONSIBILITY MATRIX)" if en else
                           "ALLEGATO C - ACCORDO QUALITÀ (MATRICE DELLE RESPONSABILITÀ)", "tit"), t, Spacer(1, 2 * mm), J(leg)]


def story_it(code):
    s, a = SUP[code], AGR[code]
    sign = dd(a["date"])
    start = sign + dt.timedelta(days=(7 - sign.weekday()) % 7 + 14)
    start = start.replace(day=1) if start.day > 1 else start
    st = [Spacer(1, 4 * mm), J("CONTRATTO DI DISTRIBUZIONE", "tit"),
          J(f"di dispositivi medici - Rif. CD-{code}-{sign.year}", "c"), Spacer(1, 3 * mm), J("<b>TRA</b>", "c")]
    st += _parties_it(s, a)
    certs = certs_of(code)
    n = 0

    def A(t, ps):
        nonlocal n
        n += 1
        _art(st, n, f"Art. {n} - {t}", ps)

    A("Definizioni", ["Nel presente contratto i termini seguenti hanno il significato indicato: «Prodotti»: i dispositivi medici "
                      "elencati nell'Allegato A, come aggiornato per iscritto dalle Parti; «Territorio»: il territorio definito "
                      "all'art. 3; «Clienti»: le aziende sanitarie pubbliche e le strutture sanitarie private operanti nel "
                      "Territorio; «MDR»: il Regolamento (UE) 2017/745 e i relativi atti delegati e di esecuzione; «Certificato»: "
                      "il certificato rilasciato dall'organismo notificato che copre i Prodotti; «FSCA»: azione correttiva di "
                      "sicurezza sul campo; «FSN»: avviso di sicurezza; «UDI»: identificazione unica del dispositivo."])
    A("Oggetto", ["Il Fabbricante concede al Distributore, che accetta, il diritto di "
                  f"{'distribuire in esclusiva' if a['excl'] else 'distribuire, in via non esclusiva,'} i Prodotti nel Territorio, "
                  "acquistandoli in nome e per conto proprio e rivendendoli ai Clienti.",
                  "Il Distributore opera quale distributore ai sensi dell'art. 2, punto 34, dell'MDR e non assume in alcun caso il "
                  "ruolo di fabbricante: non modifica i Prodotti, il loro confezionamento o l'etichettatura, salvo quanto "
                  "consentito dall'art. 16, paragrafo 2, dell'MDR previa comunicazione al Fabbricante."])
    A("Territorio ed esclusiva", [f"Il Territorio è costituito dalla Regione {REGIONS}" + (" in esclusiva" if a["excl"] else "")
                                  + f" e, in via non esclusiva, da {OTHER}.",
                                  "Il Fabbricante si impegna a non nominare altri distributori nel Territorio esclusivo e a "
                                  "trasferire al Distributore le richieste di Clienti del Territorio pervenute direttamente."
                                  if a["excl"] else "Il Fabbricante resta libero di nominare altri distributori nel Territorio.",
                                  "Il Distributore può partecipare a procedure di gara pubbliche nel Territorio offrendo i "
                                  "Prodotti; il Fabbricante rilascia, a richiesta, le dichiarazioni di supporto e la "
                                  "documentazione tecnica necessaria entro cinque giorni lavorativi."])
    A("Obiettivi di acquisto", [f"Il Distributore si impegna ad acquistare Prodotti per un importo minimo annuo di "
                                f"€ {D.num(a['min_eur'])} IVA esclusa. Il mancato raggiungimento dell'obiettivo per due anni "
                                f"consecutivi consente al Fabbricante di trasformare l'esclusiva in non esclusiva, previo "
                                f"preavviso scritto di novanta giorni.",
                                "Gli obiettivi sono rivisti di comune accordo entro il 31 gennaio di ogni anno, tenendo conto "
                                "degli esiti delle gare aggiudicate nel Territorio."])
    A("Prezzi e condizioni di pagamento", [
        "I prezzi di acquisto dei Prodotti sono quelli del listino riservato al Distributore in vigore al momento "
        "dell'ordine, franco magazzino del Distributore, imballo compreso. Il listino è aggiornato una volta l'anno con "
        "effetto dal 1° gennaio; ogni variazione infrannuale deve essere comunicata per iscritto con almeno novanta giorni di "
        "preavviso e non si applica agli ordini relativi a forniture aggiudicate in gara a prezzo fisso, per la durata del "
        "relativo contratto.",
        f"I pagamenti sono effettuati a mezzo bonifico bancario a {SUP[code]['giorni_pagamento']} giorni data fattura fine mese. "
        "Le fatture sono emesse in formato elettronico tramite il Sistema di Interscambio e riportano il numero del documento "
        "di trasporto, i codici, i lotti e le quantità effettivamente consegnate.",
        "In caso di ritardato pagamento si applicano gli interessi di cui al D.Lgs. 231/2002."])
    A("Ordini e consegne", [
        "Il Distributore trasmette gli ordini per iscritto. Il Fabbricante conferma l'ordine entro due giorni lavorativi "
        "indicando la data di consegna; in mancanza di conferma l'ordine si intende accettato.",
        "Le consegne avvengono entro dieci giorni lavorativi dalla conferma, presso il magazzino del Distributore in Granarolo "
        "dell'Emilia (BO), accompagnate da documento di trasporto recante per ciascuna riga codice, lotto, data di scadenza e "
        "quantità. Le consegne parziali sono ammesse solo previo accordo; le quantità non consegnate restano in arretrato e "
        "sono fatturate solo al momento della consegna.",
        "I Prodotti consegnati devono avere una validità residua non inferiore all'80% della validità totale, salvo diverso "
        "accordo scritto.",
        "Il Distributore controlla i Prodotti al ricevimento; i vizi apparenti sono denunciati entro otto giorni dal "
        "ricevimento, quelli occulti entro otto giorni dalla scoperta."])
    A("Obblighi del Fabbricante in materia di conformità", [
        "Il Fabbricante garantisce che i Prodotti sono conformi all'MDR o, per i Prodotti immessi sul mercato in base al "
        "regime transitorio, all'art. 120 dell'MDR come modificato dal Regolamento (UE) 2023/607, che sono marcati CE, "
        "registrati nella banca dati europea ove richiesto e iscritti al Repertorio dei dispositivi medici del Ministero della "
        "Salute.",
        "Il Fabbricante fornisce al Distributore, prima della prima consegna e ad ogni aggiornamento, copia dei Certificati, "
        "delle dichiarazioni di conformità UE, delle istruzioni per l'uso in lingua italiana e delle schede tecniche.",
        "<b>Il Fabbricante comunica per iscritto al Distributore, entro cinque giorni lavorativi, qualsiasi rinnovo, "
        "modifica, sospensione, ritiro o scadenza dei Certificati</b>, nonché ogni variazione dei codici, dell'UDI-DI o del "
        "numero di repertorio. In caso di scadenza di un Certificato senza rinnovo, il Fabbricante si astiene dal consegnare "
        "Prodotti non coperti da Certificato valido."])
    st.append(J("Alla data di sottoscrizione i Prodotti sono coperti dai seguenti certificati:", "j"))
    for c in certs:
        if c["emesso"] <= a["date"] or c["regolamento"].startswith("MDD"):
            st.append(J(f"- {esc(c['numero'])} ({esc(c['regolamento'])}), rilasciato da {esc(nb_name(c))}", "li"))
    if not certs:
        st.append(J("- Prodotti di classe I non sterili: dichiarazione di conformità UE del Fabbricante (nessun intervento "
                    "dell'organismo notificato)", "li"))
    A("Obblighi del Distributore (art. 14 MDR)", [
        "Prima di mettere a disposizione i Prodotti il Distributore verifica che: (i) rechino la marcatura CE e sia stata "
        "redatta la dichiarazione di conformità UE; (ii) siano accompagnati dalle informazioni di cui all'art. 10, paragrafo "
        "11, dell'MDR; (iii) per i Prodotti importati, l'importatore abbia adempiuto agli obblighi dell'art. 13; (iv) sia "
        "stato attribuito l'UDI.",
        "Il Distributore assicura che le condizioni di immagazzinamento e di trasporto rispettino quelle indicate dal "
        "Fabbricante e conserva la registrazione dei reclami, dei Prodotti non conformi e dei richiami.",
        "Il Distributore che ritiene o ha motivo di credere che un Prodotto non sia conforme non lo mette a disposizione fino "
        "alla sua conformità e ne informa immediatamente il Fabbricante."])
    A("Tracciabilità e UDI", [
        "Il Distributore registra per ogni consegna ai Clienti il codice del Prodotto, l'UDI-DI, il lotto, la data di scadenza, "
        "la quantità, il Cliente destinatario, il numero e la data del documento di trasporto, e conserva tali dati per almeno "
        "dieci anni (quindici per i dispositivi impiantabili), ai sensi dell'art. 25 dell'MDR.",
        "Il Distributore è in grado di fornire al Fabbricante, entro 24 ore dalla richiesta, l'elenco completo dei Clienti che "
        "hanno ricevuto un determinato lotto, con le relative quantità e date di consegna."])
    A("Vigilanza, avvisi di sicurezza e richiami", [
        "Il Distributore trasmette al Fabbricante entro due giorni lavorativi ogni reclamo o segnalazione di incidente "
        "ricevuta dai Clienti, con tutte le informazioni disponibili; gli incidenti gravi sono comunicati entro 24 ore.",
        "In caso di FSCA o di richiamo il Fabbricante invia al Distributore l'avviso di sicurezza (FSN) in lingua italiana e "
        "l'elenco dei lotti interessati. Il Distributore, entro 48 ore dalla ricezione, inoltra l'avviso a tutti i Clienti che "
        "hanno ricevuto i lotti interessati, mediante PEC o altro mezzo che ne attesti la ricezione, blocca le giacenze, "
        "raccoglie i moduli di riscontro e ne trasmette copia al Fabbricante.",
        "I costi delle azioni correttive, del ritiro e della sostituzione dei Prodotti sono a carico del Fabbricante, salvo che "
        "la non conformità derivi da cattiva conservazione da parte del Distributore."])
    A("Garanzia e responsabilità", [
        "Il Fabbricante garantisce che i Prodotti sono esenti da vizi e conformi alle specifiche per tutta la loro validità. "
        "I Prodotti difettosi sono sostituiti senza oneri.",
        "Il Fabbricante tiene indenne il Distributore da ogni danno, costo o pretesa di terzi derivante da difetti di "
        "progettazione o fabbricazione dei Prodotti, ai sensi del D.P.R. 224/1988 e successive modifiche."])
    A("Assicurazione", ["Il Fabbricante mantiene per tutta la durata del contratto una polizza di responsabilità civile prodotti "
                        "con massimale non inferiore a € 5.000.000,00 per sinistro e ne fornisce copia a richiesta. Il "
                        "Distributore mantiene una polizza RC verso terzi e operai con massimale non inferiore a € 2.500.000,00."])
    A("Marchi e materiale promozionale", ["Il Distributore può utilizzare i marchi del Fabbricante al solo fine della "
                                          "promozione dei Prodotti nel Territorio. Il materiale promozionale è fornito dal "
                                          "Fabbricante ed è conforme all'art. 7 dell'MDR."])
    A("Riservatezza e protezione dei dati", ["Le Parti mantengono riservate le informazioni commerciali e tecniche ricevute. "
                                             "I dati dei Clienti comunicati al Fabbricante per finalità di vigilanza sono "
                                             "trattati ai sensi del Regolamento (UE) 2016/679."])
    A("Durata e recesso", [f"Il contratto ha durata di {a['term']} anni dalla sottoscrizione e si rinnova tacitamente di anno in "
                           f"anno salvo disdetta comunicata a mezzo PEC con almeno sei mesi di preavviso.",
                           "Ciascuna Parte può risolvere il contratto ai sensi dell'art. 1456 c.c. in caso di grave "
                           "inadempimento degli obblighi di cui agli artt. 7, 8, 10 e 11.",
                           "Alla cessazione del contratto il Fabbricante riacquista, a richiesta del Distributore, le giacenze "
                           "integre al prezzo di acquisto, e garantisce la fornitura dei Prodotti necessari all'esecuzione dei "
                           "contratti di gara in corso fino alla loro scadenza."])
    A("Formazione e supporto tecnico", ["Il Fabbricante fornisce al personale commerciale e di magazzino del Distributore "
                                        "la formazione sui Prodotti e, a richiesta, il supporto di propri specialisti di "
                                        "prodotto per l'avvio delle forniture presso i Clienti, le prove in uso e la "
                                        "formazione del personale sanitario.",
                                        "Il Fabbricante mette a disposizione la campionatura gratuita richiesta per la "
                                        "partecipazione alle gare, nei limiti di 20 pezzi per codice e per procedura."])
    A("Resi, Prodotti in scadenza e conto deposito", [
        "Il Fabbricante accetta il reso dei Prodotti integri con validità residua inferiore a sei mesi, in cambio di Prodotti "
        "di pari valore con validità piena, entro il limite del 2% degli acquisti annui.",
        "Per i dispositivi impiantabili il Distributore può costituire presso i Clienti depositi in conto visione; il "
        "Fabbricante riconosce le condizioni di reintegro e di fatturazione al consumo previste dai contratti con i Clienti."])
    A("Modello 231 e anticorruzione", ["Le Parti dichiarano di conoscere il D.Lgs. 231/2001 e di aver adottato o di "
                                       "rispettare i principi del Modello di organizzazione e del Codice etico dell'altra "
                                       "Parte. Le Parti si impegnano a non offrire o promettere utilità a dipendenti pubblici "
                                       "o a operatori sanitari in relazione alla promozione dei Prodotti, nel rispetto del "
                                       "Codice etico di Confindustria Dispositivi Medici."])
    A("Forza maggiore", ["Nessuna Parte è responsabile per l'inadempimento dovuto a eventi al di fuori del proprio "
                         "ragionevole controllo, purché ne dia tempestiva comunicazione scritta. Se l'evento si protrae per "
                         "oltre novanta giorni ciascuna Parte può recedere dal contratto senza penali."])
    A("Cessione e comunicazioni", ["Il contratto non può essere ceduto senza il consenso scritto dell'altra Parte. Le "
                                   "comunicazioni previste dal contratto sono effettuate per iscritto agli indirizzi PEC delle "
                                   f"Parti; per il Distributore: {PEC_ADDR}."])
    A("Legge applicabile e foro competente", ["Il contratto è regolato dalla legge italiana. Per ogni controversia è "
                                              "competente in via esclusiva il Foro di Bologna."])
    A("Disposizioni finali", ["Il contratto sostituisce ogni precedente accordo tra le Parti sul medesimo oggetto. Eventuali "
                              "modifiche sono valide solo se concordate per iscritto. Gli allegati formano parte integrante del "
                              "contratto."])
    st += [CondPageBreak(55 * mm), Spacer(1, 5 * mm), J(f"Bologna, {d_it(sign)}"),
           Table([[J(f"Per il Fabbricante<br/>{esc(a['signer'][0])}"), J(f"Per il Distributore<br/>{esc(ALESSANDRO['name'])}")],
                  [D.Signature(f"agr{code}a"), D.Signature(f"agr{code}b")]], colWidths=[85 * mm, 85 * mm]),
           Spacer(1, 4 * mm),
           J("Ai sensi degli artt. 1341 e 1342 c.c. le Parti approvano specificamente le clausole di cui agli artt. 3 "
             "(Territorio ed esclusiva), 4 (Obiettivi di acquisto), 11 (Garanzia e responsabilità), 15 (Durata e recesso) e 16 "
             "(Foro competente)."),
           Table([[D.Signature(f"agr{code}c", w=38 * mm), D.Signature(f"agr{code}d", w=38 * mm)]], colWidths=[85 * mm, 85 * mm]),
           PageBreak(), J("ALLEGATO A - PRODOTTI", "tit"), annex_table(code, False), Spacer(1, 4 * mm),
           J("ALLEGATO B - REFERENTI", "tit"),
           D.table([["Ruolo", "Fabbricante", "Distributore"],
                    ["Commerciale", f"{s['contatto']}", f"{P['mv10']['name']} - {P['mv10']['email']}"],
                    ["Qualità e vigilanza", f"{s['qualita']}", f"{ELENA['name']} (PRRC) - {ELENA['email']}"],
                    ["Amministrazione", f"amministrazione@{s['email_dominio']}", f"{P['mv02']['name']} - {P['mv02']['email']}"]],
                   [35 * mm, 65 * mm, 75 * mm], font_size=8, S=ST)] + qa_annex(False) + storage_annex(code, False)
    return st


def story_en(code):
    s, a = SUP[code], AGR[code]
    sign = dd(a["date"])
    st = [Spacer(1, 4 * mm), J("DISTRIBUTION AGREEMENT", "tit"), J(f"for medical devices - Ref. DA-{code}-{sign.year}", "c"),
          Spacer(1, 3 * mm), J(f"This Agreement is made on {d_en(sign)}"), J("<b>BETWEEN</b>", "c")]
    st += _parties_en(s, a)
    n = 0

    def A(t, ps):
        nonlocal n
        n += 1
        _art(st, n, f"{n}. {t.upper()}", ps)

    A("Definitions", ["\"Products\" means the medical devices listed in Annex A, as amended in writing from time to time; "
                      "\"Territory\" means the territory defined in Clause 3; \"Customers\" means public health authorities, "
                      "hospitals and private healthcare facilities in the Territory; \"MDR\" means Regulation (EU) 2017/745 and "
                      "its delegated and implementing acts; \"Certificate\" means any certificate issued by a notified body "
                      "covering the Products; \"FSCA\" means a field safety corrective action and \"FSN\" a field safety notice; "
                      "\"UDI\" means the unique device identifier."])
    A("Appointment", [f"The Supplier appoints the Distributor as its {'exclusive' if a['excl'] else 'non-exclusive'} distributor "
                      "of the Products in the Territory, and the Distributor accepts the appointment. The Distributor buys and "
                      "resells the Products in its own name and for its own account.",
                      "The Distributor acts as a distributor within the meaning of Article 2(34) MDR. It shall not modify the "
                      "Products, their packaging or labelling, save as permitted by Article 16(2) MDR after notice to the "
                      "Supplier. Italian translations of labels and instructions for use are provided by the Supplier."])
    A("Territory", [f"The Territory is the Region of {REGIONS}, Italy" + (" (exclusive)" if a["excl"] else "")
                    + ", and, on a non-exclusive basis, the provinces of Mantova and Cremona (Lombardy), Rovigo (Veneto) and "
                      "Pesaro e Urbino (Marche).",
                    "The Distributor may take part in public tenders in the Territory offering the Products. The Supplier shall "
                    "provide, within five (5) business days of request, the declarations, technical files extracts, "
                    "certificates and samples reasonably required for the tender."])
    A("Minimum purchases", [f"The Distributor shall purchase Products for at least EUR {D.num_en(a['min_eur'])} (net) in each "
                            f"contract year. If the minimum is not met in two consecutive years, the Supplier may, on ninety "
                            f"(90) days' written notice, convert the appointment into a non-exclusive one.",
                            "Targets shall be reviewed in good faith by 31 January each year in the light of the tenders "
                            "awarded in the Territory."])
    A("Prices and payment", [
        "The Products are sold at the prices of the Supplier's distributor price list in force on the date of the order, "
        "delivered DAP Distributor's warehouse in Granarolo dell'Emilia (Incoterms 2020), packaging included. The price list "
        "is updated once a year with effect from 1 January. Any mid-year increase requires ninety (90) days' prior written "
        "notice and shall not apply to quantities required to perform public contracts awarded at fixed prices.",
        f"Invoices are issued at the end of each calendar month for the Products shipped during that month, referring to the "
        f"delivery notes, and quoting item codes, lot numbers and quantities actually shipped. Back-ordered quantities shall "
        f"only be invoiced once shipped. Payment is due by bank transfer {SUP[code]['giorni_pagamento']} days end of month "
        f"from the date of invoice.",
        "Intra-Community supplies are invoiced without VAT under the reverse-charge mechanism (Article 138 of Directive "
        "2006/112/EC); the Distributor's Italian VAT number shall be stated on each invoice."])
    A("Orders and delivery", [
        "Orders shall be placed in writing. The Supplier shall confirm each order within two (2) business days stating the "
        "delivery date. Delivery shall take place within ten (10) business days of confirmation, with a delivery note stating "
        "for each line the item code, lot number, expiry date and quantity.",
        "Products shall have a remaining shelf life of at least 80% of their total shelf life at delivery, unless otherwise "
        "agreed in writing.",
        "The Distributor shall inspect the Products on receipt and notify apparent defects or shortages within eight (8) days "
        "of receipt, and hidden defects within eight (8) days of discovery."])
    A("Regulatory obligations of the Supplier", [
        "The Supplier warrants that the Products comply with the MDR or, where placed on the market under the transitional "
        "provisions, with Article 120 MDR as amended by Regulation (EU) 2023/607; that they bear the CE marking; and that they "
        "are registered in EUDAMED where required and in the Italian medical device database (Repertorio).",
        "The Supplier shall provide, before the first delivery and upon each update, copies of the Certificates, the EU "
        "declarations of conformity, the instructions for use in Italian and the product data sheets.",
        "<b>The Supplier shall notify the Distributor in writing within five (5) business days of any renewal, amendment, "
        "suspension, withdrawal or expiry of any Certificate</b>, and of any change to item codes, UDI-DI or registration "
        "numbers. The Supplier shall not ship Products that are not covered by a valid Certificate."])
    certs = certs_of(code)
    if certs:
        st.append(J("At the date of signature the Products are covered by the following certificate(s):"))
        for c in certs:
            if c["emesso"] <= a["date"]:
                st.append(J(f"- {esc(c['numero'])} ({esc(c['regolamento'])}), issued by {esc(nb_name(c))}", "li"))
    else:
        st.append(J("The Products are class I non-sterile devices: no notified body certificate is required; the Supplier "
                    "provides its EU declaration of conformity (and, for the gloves, the EU type-examination certificate "
                    "under Regulation (EU) 2016/425 on personal protective equipment)."))
    A("Obligations of the Distributor (Article 14 MDR)", [
        "Before making a Product available, the Distributor shall verify that it bears the CE marking and that an EU "
        "declaration of conformity has been drawn up, that it is accompanied by the information required by Article 10(11) "
        "MDR, that the importer has complied with Article 13 MDR where applicable, and that a UDI has been assigned.",
        "The Distributor shall store and transport the Products under the conditions specified by the Supplier and keep a "
        "register of complaints, non-conforming products and recalls.",
        "Where the Distributor considers or has reason to believe that a Product is not in conformity, it shall not make it "
        "available until it has been brought into conformity and shall inform the Supplier without delay."])
    A("Traceability", [
        "The Distributor shall record, for each delivery to Customers, the item code, UDI-DI, lot number, expiry date, "
        "quantity, Customer and delivery note, and keep these records for at least ten (10) years (fifteen (15) for "
        "implantable devices) in accordance with Article 25 MDR.",
        "Upon request, the Distributor shall provide within twenty-four (24) hours the list of Customers that received a "
        "given lot, with quantities and delivery dates."])
    A("Vigilance, field safety notices and recalls", [
        "The Distributor shall forward to the Supplier within two (2) business days any complaint or incident report received "
        "from Customers; serious incidents shall be reported within twenty-four (24) hours.",
        "In case of an FSCA or recall the Supplier shall send the Distributor the FSN in Italian and the list of affected lots. "
        "Within forty-eight (48) hours of receipt the Distributor shall forward the FSN to every Customer that received an "
        "affected lot, by certified email (PEC) or another means providing proof of receipt, quarantine its stock, collect "
        "the Customers' acknowledgement forms and send copies to the Supplier.",
        "All costs of corrective actions, retrieval and replacement of Products shall be borne by the Supplier, unless the "
        "non-conformity results from improper storage by the Distributor."])
    A("Warranty and indemnity", [
        "The Supplier warrants that the Products are free from defects in design, materials and workmanship and conform to "
        "their specifications throughout their shelf life. Defective Products shall be replaced free of charge.",
        "The Supplier shall indemnify and hold harmless the Distributor against all losses, costs and third-party claims "
        "arising out of defects in the Products, including under the Italian product liability rules (Legislative Decree "
        "206/2005)."])
    A("Insurance", ["The Supplier shall maintain product liability insurance with a limit of not less than EUR 5,000,000 per "
                    "occurrence for the duration of this Agreement and for five years thereafter, and shall provide a "
                    "certificate of insurance on request."])
    A("Trademarks and promotion", ["The Distributor may use the Supplier's trademarks solely to promote the Products in the "
                                   "Territory. Promotional material supplied by the Supplier shall comply with Article 7 MDR."])
    A("Confidentiality and data protection", ["Each Party shall keep confidential the other Party's commercial and technical "
                                              "information. Customer data shared for vigilance purposes shall be processed in "
                                              "accordance with Regulation (EU) 2016/679."])
    A("Term and termination", [f"This Agreement enters into force on the date of signature for an initial term of {a['term']} "
                               f"years and is thereafter renewed automatically for successive one-year periods unless terminated "
                               f"by either Party with six (6) months' prior written notice.",
                               "Either Party may terminate this Agreement with immediate effect by written notice if the other "
                               "Party commits a material breach of Clauses 7, 8, 10 or 11 and fails to remedy it within thirty "
                               "(30) days.",
                               "On expiry or termination the Supplier shall, at the Distributor's request, buy back undamaged "
                               "stock at the purchase price and continue to supply the Products needed to perform public "
                               "contracts in force until their expiry."])
    A("Training and technical support", ["The Supplier shall train the Distributor's sales and warehouse staff on the "
                                         "Products and, on request, provide product specialists for the start of supplies at "
                                         "Customers, product evaluations and training of clinical staff.",
                                         "The Supplier shall provide free samples required for public tenders, up to twenty "
                                         "(20) units per item and per tender."])
    A("Returns and short-dated stock", ["The Supplier shall accept the return of undamaged Products with a remaining shelf "
                                        "life of less than six (6) months in exchange for Products of equal value with full "
                                        "shelf life, up to 2% of the annual purchases."])
    A("Compliance and anti-bribery", ["Each Party shall comply with applicable anti-bribery laws, including Italian "
                                      "Legislative Decree 231/2001, and with the MedTech Europe Code of Ethical Business "
                                      "Practice. Neither Party shall offer or promise any benefit to public officials or "
                                      "healthcare professionals in connection with the promotion of the Products."])
    A("Force majeure", ["Neither Party shall be liable for failure to perform caused by events beyond its reasonable "
                        "control, provided it promptly notifies the other Party. If the event lasts more than ninety (90) "
                        "days either Party may terminate this Agreement without penalty."])
    A("Assignment and notices", ["Neither Party may assign this Agreement without the other Party's prior written consent. "
                                 f"Notices shall be given in writing; notices to the Distributor shall be sent to {PEC_ADDR} "
                                 f"(certified email)."])
    A("Governing law and jurisdiction", ["This Agreement is governed by the laws of Italy, excluding the United Nations "
                                         "Convention on Contracts for the International Sale of Goods. The courts of Bologna, "
                                         "Italy, shall have exclusive jurisdiction."])
    A("Miscellaneous", ["This Agreement constitutes the entire agreement between the Parties on its subject matter. Amendments "
                        "are valid only if made in writing and signed by both Parties. This Agreement is executed in English; "
                        "the Annexes form an integral part of it."])
    st += [CondPageBreak(50 * mm), Spacer(1, 5 * mm),
           Table([[J(f"For the Supplier<br/>{esc(a['signer'][0])}<br/>{esc(a['signer'][1])}"),
                   J(f"For the Distributor<br/>{esc(ALESSANDRO['name'])}<br/>Managing Director")],
                  [D.Signature(f"agr{code}a"), D.Signature(f"agr{code}b")],
                  [J(f"Place and date: {esc(s['citta'].split(',')[0])}, {d_en(sign)}"), J(f"Place and date: Bologna, {d_en(sign)}")]],
                 colWidths=[85 * mm, 85 * mm]),
           PageBreak(), J("ANNEX A - PRODUCTS", "tit"), annex_table(code, True), Spacer(1, 4 * mm),
           J("ANNEX B - CONTACTS", "tit"),
           D.table([["Role", "Supplier", "Distributor"],
                    ["Sales", s["contatto"], f"{P['mv10']['name']} - {P['mv10']['email']}"],
                    ["Quality / vigilance", s["qualita"], f"{ELENA['name']} (PRRC) - {ELENA['email']}"],
                    ["Accounts", f"accounts@{s['email_dominio']}", f"{P['mv02']['name']} - {P['mv02']['email']}"]],
                   [35 * mm, 65 * mm, 75 * mm], font_size=8, S=ST)] + qa_annex(True) + storage_annex(code, True)
    return st


def _agr_page(code):
    s = SUP[code]

    def on_page(c, doc):
        w, h = D.A4
        c.setFont("Times-Italic", 7.5)
        c.setFillColor(D.colors.HexColor("#444444"))
        c.drawString(20 * mm, h - 12 * mm, D.safe(f"{s['ragione_sociale']} - {RAGIONE}"))
        c.drawRightString(w - 20 * mm, h - 12 * mm, D.safe(f"Ref. {'CD' if s['paese'] == 'IT' else 'DA'}-{code}-{AGR[code]['date'][:4]}"))
        # initials of both parties on every page (paper copy)
        if code in SCANNED:
            c.saveState()
            c.setStrokeColor(D.colors.HexColor("#1F2F6B"))
            c.setLineWidth(0.8)
            x0, y0 = w - 42 * mm, 14 * mm
            c.bezier(x0, y0, x0 + 4 * mm, y0 + 6 * mm, x0 + 6 * mm, y0 - 2 * mm, x0 + 10 * mm, y0 + 3 * mm)
            c.bezier(x0 + 13 * mm, y0, x0 + 15 * mm, y0 + 5 * mm, x0 + 18 * mm, y0 - 1 * mm, x0 + 22 * mm, y0 + 2 * mm)
            c.restoreState()
    return on_page


AGR_NAMES = {"M01": "Contratto distribuzione Valtrebbia 2019 firmato.pdf",
             "M02": "CONTRATTO DI DISTRIBUZIONE ORTHELIA - MEDIVALLE 2021.pdf",
             "M03": "Arnoldi contratto distrib (scan).pdf",
             "M04": "Steriltex - Distribution Agreement Medivalle signed.pdf",
             "M05": "Kessler_Distribution_Agreement_2022_executed.pdf",
             "M06": "Lindauer distribution agreement 2021 scan.pdf",
             "M07": "Haverford Surgical Europe - DA Medivalle (countersigned).pdf",
             "M08": "Nordhavn DA 2023 - final signed.pdf"}


def build_agreement(code):
    s = SUP[code]
    path = out(SRV, "Acquisti", "Contratti di distribuzione", AGR_NAMES[code])
    story = story_it(code) if s["paese"] == "IT" else story_en(code)
    sign = dd(AGR[code]["date"])
    kw = dict(title="Contratto di distribuzione" if s["paese"] == "IT" else "Distribution Agreement",
              author=s["ragione_sociale"], creator="Microsoft Word", on_page=_agr_page(code), margins=(22, 22, 20, 20),
              page_numbers="Pagina {p} di {n}" if s["paese"] == "IT" else "Page {p} of {n}")
    if code in SCANNED:
        D.scan_story(path, story, f"agr{code}", when=sign + dt.timedelta(days=3), **kw)
    else:
        D.build_pdf(path, story, **kw)
    REG.add("acquisti", path, tipo="contratto_distribuzione", fornitore=code, data=sign.isoformat(), firmato=True,
            scansionato=code in SCANNED)
    return path


# ------------------------------------------------------------------ price lists and conditions (Excel)
def _purchase_sheets():
    out_ = []
    for code in sorted(c for c in SUP if SUP[c]["tipo"] == "fabbricante"):
        s = SUP[code]
        rows_ = [[f"Listino acquisti 2026 - {s['ragione_sociale']}"], ["Valido dal 01/01/2026 - prezzi netti franco magazzino Granarolo"], [],
                 ["Codice Medivalle", "REF fabbricante", "Descrizione", "Classe", "UM", "Conf.", "Prezzo acquisto 2026 €",
                  "Note"]]
        for a in items_of(code):
            rows_.append([a["code"], a["ref"], a["descrizione"], a["classe"], a["um"], int(a["confezione"]),
                          dec(a["prezzo_acquisto"]), ""])
        out_.append({"name": s["nickname"][:28], "rows": rows_, "bold_rows": [0, 3], "freeze": "A5",
                     "formats": {6: "#,##0.0000"}})
    return out_


def listino_vendita_sheets():
    rows_ = [["LISTINO PREZZI 2026 - Medivalle Forniture Medicali S.r.l."], ["Prezzi IVA esclusa, validi dal 01/01/2026 - franco destino"],
             [], ["Codice", "Descrizione", "Famiglia", "Fabbricante", "REF", "Classe", "CND", "N. repertorio", "UDI-DI", "UM",
                  "Conf.", "Aliquota IVA", "Prezzo di listino €"]]
    for a in sorted(ART.values(), key=lambda x: x["code"]):
        rows_.append([a["code"], a["descrizione"], a["famiglia"], SUP[a["fabbricante"]]["nickname"], a["ref"], a["classe"], a["cnd"],
                      a["repertorio"], a["udi_di"], a["um"], int(a["confezione"]), f"{a['aliquota_iva']}%", dec(a["prezzo_listino"])])
    return [{"name": "Listino 2026", "rows": rows_, "bold_rows": [0, 3], "freeze": "C5", "autofilter": True,
             "formats": {12: "#,##0.0000"}}]


def listino_vendita_bytes():
    return D.xlsx_bytes(listino_vendita_sheets(), creator=P["mv04"]["name"], when=dt.datetime(2025, 12, 15, 11, 20))


def condizioni_sheets():
    rows_ = [["CONDIZIONI COMMERCIALI CLIENTI PRIVATI 2026"], ["Riservato - Direzione commerciale"], [],
             ["Cod. TS", "Cliente", "Tipo struttura", "Città", "Sconto su listino %", "Pagamento", "Agente", "Note"]]
    for c in sorted((c for c in CLI.values() if c["tipo"] == "privato"), key=lambda c: c["ts_code"]):
        note = "Fatturazione differita mensile"
        if c["codice_destinatario"] == "0000000":
            note += "; codice SDI 0000000" + (" - PEC " + c["pec"] if c["pec"] else " - inviare copia PDF via email")
        rows_.append([c["ts_code"], c["nome_teamsystem"], c["struttura_it"], c["comune"], int(c["sconto_listino_pct"]),
                      c["pagamento"], P[c["agente"]]["name"], note])
    return [{"name": "Condizioni 2026", "rows": rows_, "bold_rows": [0, 3], "freeze": "C5", "autofilter": True}]


def personale_sheets(ym):
    y, m = int(ym[:4]), int(ym[5:])
    rs = [r for r in PAYROLL if r["mese"] == ym]
    rows_ = [["STUDIO PAGHE ZANARDI & ASSOCIATI - Consulenti del lavoro"], [f"Cliente: {RAGIONE} - Riepilogo costo del personale"],
             [f"Mese di competenza: {mese(y, m, cap=True)}"], [],
             ["Reparto / centro di costo", "N. dipendenti", "Retribuzione lorda €", "Contributi c/azienda €", "Accantonamento TFR €",
              "Costo totale €"]]
    tot = [0, Decimal(0), Decimal(0), Decimal(0), Decimal(0)]
    for r in rs:
        v = [int(r["dipendenti"]), dec(r["retribuzione_lorda"]), dec(r["contributi_azienda"]), dec(r["tfr"]), dec(r["costo_totale"])]
        rows_.append([r["reparto"]] + v)
        tot = [a + b for a, b in zip(tot, v)]
    rows_.append(["TOTALE"] + tot)
    rows_ += [[], ["Dati riservati - destinatari: Amministratore Delegato, Responsabile Risorse Umane"],
              ["Contributi c/azienda calcolati con aliquota media INPS + INAIL; ratei 13a e 14a esclusi"]]
    return [{"name": f"Riepilogo {m:02d}-{y}", "rows": rows_, "bold_rows": [0, 4, 5 + len(rs)], "freeze": "B6"}]


def run():
    n = 0
    codes = sorted(c for c in SUP if SUP[c]["tipo"] == "fabbricante")
    for code in (["M02", "M07", "M03"] if sample() else codes):
        build_agreement(code)
        n += 1
    p = out(SRV, "Acquisti", "Listini fornitori", "Listino acquisti 2026.xlsx")
    D.xlsx(p, _purchase_sheets(), creator=ROBERTO["name"], when=dt.datetime(2026, 1, 12, 16, 5))
    REG.add("acquisti", p, tipo="listino_acquisti", data="2026-01-12")
    p = out(SRV, "Commerciale", "Listino prezzi 2026.xlsx")
    D.xlsx(p, listino_vendita_sheets(), creator=P["mv04"]["name"], when=dt.datetime(2025, 12, 15, 11, 20))
    REG.add("acquisti", p, tipo="listino_vendita", data="2025-12-15")
    p = out(SRV, "Commerciale", "Condizioni clienti privati 2026.xlsx")
    D.xlsx(p, condizioni_sheets(), creator=P["mv04"]["name"], when=dt.datetime(2026, 1, 20, 9, 40))
    REG.add("acquisti", p, tipo="condizioni_clienti_privati", data="2026-01-20")
    n += 3
    yms = sorted({r["mese"] for r in PAYROLL})
    for ym in pick(yms):
        y, m = int(ym[:4]), int(ym[5:])
        nm = f"Costo del personale {MESI[m - 1]} {y}.xlsx"
        nxt = dt.date(y + (m == 12), m % 12 + 1, 1)
        when = dt.datetime(nxt.year, nxt.month, 9 + R("pers", ym).randint(0, 5), 15, 30)
        p = out(SRV, "Amministrazione", "Personale", nm)
        D.xlsx(p, personale_sheets(ym), creator="Studio Paghe Zanardi", when=when)
        REG.add("acquisti", p, tipo="costo_personale", data=when.date().isoformat(), mese=ym, riservato="HR")
        n += 1
    return n
