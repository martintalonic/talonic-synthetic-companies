"""Medivalle (07): the tenders office folder on the file server (Archivos - Server/Ufficio Gare).

One folder per tender G1-G8. Awarded tenders: disciplinare, capitolato tecnico, economic offers (PDF and the signed
.pdf.p7m uploaded to the platform), the award decision, the supply contracts. G4 also holds the 2026 price-revision
exchange. Open tenders (G7, G8): disciplinare, capitolato, clarifications, DGUE draft, Chiara's checklist and the
technical report draft. Every CIG, date and price comes from the truth (gare*.csv, contratti_pa.csv, prezzi_contratto.csv).
"""
import datetime as dt
import os
from decimal import Decimal, ROUND_HALF_UP
from xml.sax.saxutils import escape

from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Spacer, PageBreak, CondPageBreak, KeepTogether

from .base import (D, SRV, out, REG, pick, R, rows, dd, dec, m2, CLI, ART, GARE, GLOT, GDOC, CTR, CPRICE, SUP, EMP, P,
                   RAGIONE, PIVA, SEDE, SEDE_TXT, PEC_ADDR, TEL, REA, CAPITALE, BANK1, d_it, d_long, eur, num_it, price_it,
                   qty_it, cms_sign, medivalle_letterhead, sample, ALESSANDRO, CHIARA, LUCA, ELENA)

mm = D.mm
from comun import fmt_iban  # noqa: E402
BASE = ("Ufficio Gare",)
CF_LR = EMP.get("legale_rappresentante_cf", "")


# ------------------------------------------------------------------ styles and text helpers
def _styles(font="Times", size=9.8):
    S = D.styles(size, font)
    S["j"] = ParagraphStyle("gj", parent=S["j"], fontSize=size, leading=size * 1.36, spaceAfter=4, alignment=TA_JUSTIFY)
    S["li"] = ParagraphStyle("gli", parent=S["j"], leftIndent=8 * mm, firstLineIndent=-4 * mm, spaceAfter=2)
    S["art"] = ParagraphStyle("gart", parent=S["j"], fontName=S["_bold"], spaceBefore=6, spaceAfter=3, keepWithNext=1)
    S["tit"] = ParagraphStyle("gtit", parent=S["j"], fontName=S["_bold"], fontSize=size + 3, leading=(size + 3) * 1.3,
                              alignment=TA_CENTER, spaceAfter=4)
    S["sub"] = ParagraphStyle("gsub", parent=S["j"], alignment=TA_CENTER, spaceAfter=8)
    S["c"] = ParagraphStyle("gc", parent=S["j"], alignment=TA_CENTER)
    return S


ST = _styles("Times", 10.4)
SH = _styles("Helvetica", 9.2)


def esc(s):
    return escape(D.safe(str(s)))


def J(text, style="j", S=None):
    return D.P(text, style, S or ST, markup=True)


def article(story, n, title, paras, S=None):
    S = S or ST
    story.append(CondPageBreak(24 * mm))
    story.append(J(f"Art. {n} - {esc(title)}", "art", S))
    k = 0
    for p in paras:
        if isinstance(p, tuple):
            story.append(J(p[1], "li", S))
        else:
            k += 1
            story.append(J(f"{n}.{k} {p}", "j", S))


def grid(rows_, widths, right=(), font=8.2, header=True, S=None):
    return D.table(rows_, widths, header=header, right=right, font_size=font, S=S or ST, header_bg="#E6E6E6")


def ente(code):
    return CLI[code]


def ente_name(code):
    return CLI[code]["ragione_sociale"]


ENTE_SERV = {"P01": "UO Farmacia e Logistica - Area Acquisizione Dispositivi Medici",
             "P02": "Servizio Acquisti Metropolitano - UO Beni Sanitari",
             "P03": "UO Acquisizione Beni e Servizi", "P04": "Servizio Unico Acquisti e Logistica",
             "P05": "Servizio Acquisti, Patrimonio e Logistica", "P06": "UO Acquisti Aziendali - Area Vasta",
             "P07": "Dipartimento Tecnico - UO Approvvigionamenti", "P08": "UO Acquisti e Logistica",
             "P09": "Provveditorato - Economato"}
DIRETTORE = {"P01": "Dott. Stefano Vandelli", "P02": "Dott.ssa Cristina Bonazzi", "P03": "Dott. Gianluca Mantovani",
             "P04": "Dott.ssa Paola Gibertini", "P05": "Dott. Alberto Ruggeri", "P06": "Dott. Massimo Gori",
             "P07": "Dott.ssa Federica Ollari", "P08": "Dott. Enrico Bertolini", "P09": "Dott. Luigi Cavazza"}
FORO = {"BO": "Bologna", "FE": "Ferrara", "MO": "Modena", "RN": "Rimini", "PR": "Parma", "RE": "Reggio Emilia"}


def ente_page(code, ref=""):
    c = ente(code)

    def on_page(cv, doc):
        w, h = D.A4
        cv.setFillColor(D.colors.HexColor("#1E4E79"))
        cv.rect(18 * mm, h - 24 * mm, 9 * mm, 9 * mm, stroke=0, fill=1)
        cv.setFillColor(D.colors.white)
        cv.setFont("Helvetica-Bold", 7)
        cv.drawCentredString(22.5 * mm, h - 20.8 * mm, "SSR")
        cv.setFillColor(D.colors.HexColor("#1E4E79"))
        cv.setFont("Helvetica", 6.5)
        cv.drawString(30 * mm, h - 15.5 * mm, D.safe("Servizio Sanitario Regionale Emilia-Romagna"))
        cv.setFont("Helvetica-Bold", 9.5)
        cv.drawString(30 * mm, h - 20 * mm, D.safe(c["ragione_sociale"]))
        cv.setFont("Helvetica", 7)
        cv.drawString(30 * mm, h - 24 * mm, D.safe(ENTE_SERV[code]))
        cv.setFillColor(D.colors.HexColor("#444444"))
        cv.setFont("Helvetica", 6)
        cv.drawRightString(w - 18 * mm, h - 15.5 * mm, D.safe(f"{c['indirizzo']} - {c['cap']} {c['comune']} ({c['provincia']})"))
        cv.drawRightString(w - 18 * mm, h - 19 * mm, D.safe(f"C.F. e P.IVA {c['partita_iva']}"))
        cv.drawRightString(w - 18 * mm, h - 22.5 * mm, D.safe(f"PEC {c['pec']}"))
        cv.setStrokeColor(D.colors.HexColor("#1E4E79"))
        cv.line(18 * mm, h - 27 * mm, w - 18 * mm, h - 27 * mm)
        if ref:
            cv.setFont("Helvetica", 6.3)
            cv.drawString(18 * mm, 12 * mm, D.safe(ref))
    return on_page


def gara_lots(gid, awarded_only=False):
    out_ = [l for l in GLOT if l["gara"] == gid]
    return [l for l in out_ if l["esito"] == "aggiudicato"] if awarded_only else out_


def lot_label(l):
    return "Lotto unico" if l["lotto"] == "U" else f"Lotto {l['lotto']}"


def old_code(gid):
    """D.Lgs. 50/2016 for tenders published before 1 July 2023 rules (G2, G4)."""
    return "50/2016" in GARE[gid]["procedura"]


def months_txt(n):
    return {24: "ventiquattro", 36: "trentasei", 48: "quarantotto"}.get(int(n), str(n)) + f" ({n}) mesi"


# triennial (contract-duration) estimated quantities per lot, so that sum(qty x adjudicated price) ~ adjudicated amount
def lot_quantities(l):
    items = l["articoli"].split("|")
    contract = next((c for c in CTR.values() if c["gara"] == l["gara"] and c["lotto"] == l["lotto"]
                     and c["cliente"] == GARE[l["gara"]]["ente"]), None)
    target = dec(l["importo_aggiudicato"]) if l["importo_aggiudicato"] else dec(l["base_asta"]) * Decimal("0.8")
    rr = R("qty", l["gara"], l["lotto"])
    w = [Decimal(str(rr.uniform(0.6, 1.4))) for _ in items]
    tot_w = sum(w)
    out_ = []
    for it, wi in zip(items, w):
        if contract:
            p = dec(CPRICE[(contract["id"], it)]["prezzo_aggiudicato"])
        else:
            p = dec(ART[it]["prezzo_listino"]) * Decimal("0.8")
        pack = int(ART[it]["confezione"])
        q = int((target * wi / tot_w / p) / pack) * pack
        out_.append((it, max(pack, q), p))
    return out_


def base_unit(l, it):
    """Unit base price in the tender (base d'asta / estimated quantities, rounded like the ente would)."""
    p = dec(ART[it]["prezzo_listino"]) * Decimal("1.02")
    return p.quantize(Decimal("0.0001") if p < 1 else Decimal("0.01"), ROUND_HALF_UP)


# ------------------------------------------------------------------ specs per family (capitolato)
SPECS = {
    "Cateteri venosi centrali e PICC": [
        "Materiale del corpo catetere: poliuretano termosensibile radiopaco, privo di DEHP e lattice",
        "Punta morbida atraumatica; marcature centimetriche lungo tutto il catetere",
        "Kit completo per tecnica di Seldinger: ago introduttore, guida metallica con punta J in nitinol o acciaio, dilatatore, bisturi, siringa, clamp e ala di fissaggio",
        "Lumi identificati da codice colore, con indicazione del calibro e del flusso gravitazionale sul raccordo",
        "Confezionamento singolo sterile (ossido di etilene), etichetta con UDI in formato leggibile e AIDC",
        "Classe di rischio III ai sensi del Reg. (UE) 2017/745; iscrizione al Repertorio dei Dispositivi Medici"],
    "Cateteri venosi periferici": [
        "Dispositivo di sicurezza passivo che si attiva automaticamente al ritiro dell'ago (conforme D.Lgs. 19/2014)",
        "Cannula in poliuretano radiopaco, con alette di fissaggio e valvola anti-reflusso emostatica",
        "Camera di flashback visibile; codifica colore ISO 10555-5 per calibro",
        "Confezionamento singolo sterile, apertura a petalo, UDI sul confezionamento primario e secondario",
        "Classe di rischio IIa ai sensi del Reg. (UE) 2017/745"],
    "Viti per osteosintesi": [
        "Lega di titanio Ti-6Al-4V ELI (ISO 5832-3), testa con impronta esalobata",
        "Viti autofilettanti, filettatura corticale o spongiosa secondo codice, versioni cannulate ove richiesto",
        "Fornitura sterile in confezione singola con etichette adesive di tracciabilità per cartella clinica (UDI-DI, lotto, scadenza)",
        "Disponibilità in conto deposito presso il blocco operatorio con reintegro entro 48 ore",
        "Classe di rischio IIb ai sensi del Reg. (UE) 2017/745; iscrizione al Repertorio dei Dispositivi Medici"],
    "Placche per osteosintesi": [
        "Placche a stabilità angolare in lega di titanio, profilo ribassato, fori combinati compressione/bloccaggio",
        "Compatibilità con viti corticali 3,5 mm e viti a stabilità angolare del medesimo sistema",
        "Strumentario dedicato in comodato d'uso gratuito per l'intera durata contrattuale",
        "Fornitura sterile in confezione singola con etichette di tracciabilità per cartella clinica",
        "Classe di rischio IIb ai sensi del Reg. (UE) 2017/745"],
    "Medicazioni": [
        "Medicazioni sterili in confezione singola peel-open, dimensioni nominali con tolleranza ±5%",
        "Schiume in poliuretano: capacità di assorbimento dichiarata secondo EN 13726-1, bordo adesivo in silicone ove previsto",
        "Medicazioni all'argento: rilascio di ioni argento documentato per almeno 7 giorni",
        "Idrocolloidi e alginati: dati di assorbimento e di gelificazione da scheda tecnica",
        "Classe di rischio dichiarata dal fabbricante (I sterile, IIa, IIb) e iscrizione al Repertorio"],
    "Suturatrici meccaniche": [
        "Suturatrici monouso con lama integrata e doppia/tripla fila di punti in titanio sfalsati",
        "Ricariche colore-codificate per spessore di tessuto, compatibili con la suturatrice offerta",
        "Suturatrici circolari con incudine basculante e indicatore di chiusura",
        "Confezionamento sterile singolo con UDI; formazione al personale di sala operatoria a carico del fornitore",
        "Classe di rischio IIa o IIb ai sensi del Reg. (UE) 2017/745"],
    "Circuiti e accessori per anestesia": [
        "Circuiti coassiali o a doppio tubo estensibile, privi di lattice e DEHP, con sacca reservoir",
        "Filtri HME con efficienza di filtrazione batterica e virale >= 99,99% e spazio morto dichiarato",
        "Raccordi conici 22/15 mm conformi a ISO 5356-1",
        "Confezionamento singolo pulito o sterile secondo codice, con UDI",
        "Classe di rischio IIa ai sensi del Reg. (UE) 2017/745"],
    "Siringhe": [
        "Siringhe sterili monouso a tre pezzi con attacco luer lock (ISO 80369-7), scala graduata indelebile",
        "Pistone con doppio anello di tenuta, privo di lattice; siringhe da 50 ml compatibili con le pompe in uso",
        "Confezionamento singolo in blister peel-open",
        "Classe di rischio IIa ai sensi del Reg. (UE) 2017/745 o certificazione valida ai sensi del regime transitorio"],
    "Aghi ipodermici": [
        "Aghi sterili monouso con cono codificato a colori ISO 6009, affilatura a tre sfaccettature, lubrificazione siliconica",
        "Cappuccio protettivo; confezionamento singolo",
        "Classe di rischio IIa ai sensi del Reg. (UE) 2017/745 o certificazione valida ai sensi del regime transitorio"],
    "Accessori per infusione": [
        "Rubinetti a tre vie con rotazione a 360 gradi e indicatore di flusso; prolunghe con raccordi luer lock maschio/femmina",
        "Materiali privi di DEHP e lattice, resistenti ai lipidi",
        "Confezionamento singolo sterile; classe di rischio IIa"],
    "Teli chirurgici": [
        "Teli in TNT a tre strati conformi a EN 13795-1 (prestazioni elevate nell'area critica)",
        "Kit procedurali con composizione dichiarata e etichette di tracciabilità staccabili",
        "Confezionamento sterile, indicatore di sterilizzazione, UDI",
        "Classe di rischio I sterile (Is) con certificato dell'organismo notificato per gli aspetti di sterilità"],
    "Camici chirurgici": [
        "Camici rinforzati conformi a EN 13795-1, polsini in maglina, chiusura a nastro con cartoncino di passaggio",
        "Taglie L e XL, confezione singola sterile con due asciugamani",
        "Classe di rischio I sterile (Is)"],
}


def family(it):
    return ART[it]["famiglia"]


# ------------------------------------------------------------------ disciplinare di gara
def disciplinare_story(gid):
    g = GARE[gid]
    code = g["ente"]
    e = ente(code)
    old = old_code(gid)
    lex = "D.Lgs. 18 aprile 2016, n. 50" if old else "D.Lgs. 31 marzo 2023, n. 36"
    lx = "D.Lgs. 50/2016" if old else "D.Lgs. 36/2023"
    lots = gara_lots(gid)
    pub = dd(g["pubblicazione"])
    due = dd(g["scadenza_originale"] or g["scadenza_offerte"])
    quesiti = due - dt.timedelta(days=12)
    seduta = due + dt.timedelta(days=1 if due.weekday() < 4 else 3)
    oepv = "economicamente più vantaggiosa" in g["procedura"]
    enti = g["enti"].split("|")
    story = [Spacer(1, 4 * mm),
             J(esc(g["procedura"].split(",")[0].upper()), "tit"),
             J(f"<b>{esc(g['oggetto'])}</b>", "sub"),
             J(f"DISCIPLINARE DI GARA", "tit"),
             J(f"Approvato con {esc(g['atto'] if g['stato'] == 'in_corso' else 'determinazione a contrarre')} - "
               f"Responsabile Unico del Progetto: {esc(g['rup'])}", "sub")]
    rows_ = [["Lotto", "CIG", "Descrizione", "Importo a base d'asta (IVA esclusa)"]]
    for l in lots:
        rows_.append([lot_label(l), l["cig"], l["descrizione"], eur(l["base_asta"])])
    tot = sum(dec(l["base_asta"]) for l in lots)
    rows_.append(["", "", "Totale", eur(tot)])
    story.append(grid(rows_, [18 * mm, 26 * mm, 84 * mm, 44 * mm], right=(3,), font=8.4))
    story.append(Spacer(1, 3 * mm))
    n = 0

    TITLES = []

    def A(title, paras):
        nonlocal n
        n += 1
        TITLES.append(title)
        article(story, n, title, paras)

    A("Premesse", [
        f"Con il provvedimento indicato in epigrafe {esc(e['ragione_sociale'])} (di seguito anche «Azienda» o «Stazione "
        f"appaltante») ha disposto di affidare, mediante {esc(g['procedura'].split(',')[0].lower())}, la "
        f"{esc(g['oggetto'][0].lower() + g['oggetto'][1:])}.",
        f"La procedura è interamente svolta in modalità telematica attraverso la piattaforma di approvvigionamento digitale "
        f"certificata in uso presso l'Azienda (di seguito «Piattaforma»), ai sensi dell'art. {'40 e 58 del ' if old else '25 del '}{lx}. "
        f"Il bando è stato trasmesso alla Gazzetta Ufficiale dell'Unione Europea e pubblicato sulla Banca Dati Nazionale dei "
        f"Contratti Pubblici in data {d_it(pub)}.",
        f"Il luogo di consegna principale è: {esc(e['luogo_consegna'] or e['indirizzo'])}. Codice NUTS ITH5.",
        f"Responsabile Unico del {'Procedimento' if old else 'Progetto'} (RUP): {esc(g['rup'])}, "
        f"{esc(ENTE_SERV[code])}, PEC {esc(e['pec'])}."
        + (" La procedura è svolta in forma aggregata ai sensi dell'art. 62 del D.Lgs. 36/2023: l'Azienda capofila agisce anche "
           "in nome e per conto di " + esc(ente_name(enti[1])) + ", che stipulerà un proprio contratto attuativo con CIG derivato."
           if len(enti) > 1 else ""),
    ])
    A("Documentazione di gara, chiarimenti e comunicazioni", [
        "La documentazione di gara comprende: bando di gara; il presente disciplinare con i relativi allegati; capitolato "
        "tecnico; schema di contratto; modello di offerta economica; Documento di Gara Unico Europeo (DGUE) in formato "
        "elettronico; patto di integrità.",
        f"È possibile ottenere chiarimenti mediante la proposizione di quesiti scritti da inoltrare tramite l'apposita area "
        f"della Piattaforma entro le ore 12:00 del {d_it(quesiti)}. Le risposte a tutte le richieste presentate in tempo utile "
        f"verranno fornite almeno sei giorni prima della scadenza del termine fissato per la presentazione delle offerte, "
        f"mediante pubblicazione in forma anonima sulla Piattaforma.",
        "Tutte le comunicazioni tra stazione appaltante e operatori economici si intendono validamente ed efficacemente "
        "effettuate qualora rese all'indirizzo PEC indicato dai concorrenti nella documentazione di gara e/o tramite la "
        "Piattaforma. Eventuali modifiche dell'indirizzo PEC o problemi temporanei nell'utilizzo delle forme di comunicazione "
        "devono essere tempestivamente segnalati alla stazione appaltante.",
    ])
    A("Oggetto dell'appalto, importo e suddivisione in lotti", [
        f"L'appalto è suddiviso in {len(lots)} {'lotto' if len(lots) == 1 else 'lotti'} funzionali, come indicato nella tabella "
        f"riportata in epigrafe. I concorrenti possono partecipare a uno o più lotti; l'aggiudicazione avviene per singolo lotto.",
        "Gli importi a base di gara sono al netto dell'IVA e comprensivi di ogni onere di trasporto, consegna al piano, "
        "imballaggio e formazione del personale. Gli oneri per la sicurezza da interferenze sono pari a € 0,00 trattandosi di "
        "mera fornitura.",
        "Le quantità indicate nel capitolato tecnico sono presunte e determinate sulla base dei consumi storici; esse non "
        "impegnano l'Azienda, che si riserva di variarle in aumento o in diminuzione entro il limite del quinto dell'importo "
        f"contrattuale ai sensi dell'art. {'106, comma 12' if old else '120, comma 9'} del {lx}.",
        "L'importo complessivo stimato comprensivo delle opzioni (rinnovo, proroga tecnica e quinto d'obbligo) è indicato nel "
        "bando di gara ai fini della determinazione delle soglie.",
    ])
    A("Durata, opzioni e rinnovi", [
        f"La durata del contratto è di {months_txt(g['durata_mesi'])} decorrenti dalla data di attivazione della fornitura "
        f"indicata nella lettera di avvio dell'esecuzione.",
        "L'Azienda si riserva la facoltà di rinnovare il contratto alle medesime condizioni per una durata massima pari a "
        "dodici mesi, previa comunicazione scritta al fornitore almeno sessanta giorni prima della scadenza.",
        f"La durata del contratto in corso di esecuzione potrà essere modificata per il tempo strettamente necessario alla "
        f"conclusione delle procedure per l'individuazione del nuovo contraente (proroga tecnica, art. "
        f"{'106, comma 11' if old else '120, comma 11'} del {lx}), per un massimo di sei mesi.",
    ])
    A("Soggetti ammessi e requisiti di partecipazione", [
        f"Sono ammessi a partecipare gli operatori economici di cui all'art. {'45' if old else '65'} del {lx}, anche in forma "
        "di raggruppamento temporaneo o consorzio, in possesso dei requisiti di seguito indicati.",
        f"Requisiti generali: assenza delle cause di esclusione di cui agli artt. {'80' if old else '94-98'} del {lx}.",
        "Requisiti di idoneità professionale: iscrizione nel registro tenuto dalla Camera di commercio, industria, artigianato "
        "e agricoltura per attività coerenti con quelle oggetto della presente procedura.",
        "Requisiti di capacità tecnica: possesso di un sistema di gestione della qualità certificato UNI EN ISO 9001 in corso "
        "di validità relativo alla commercializzazione di dispositivi medici; per i distributori, impegno a garantire la "
        "tracciabilità di ciascun lotto fornito fino all'unità operativa utilizzatrice.",
        "I dispositivi offerti devono essere conformi al Regolamento (UE) 2017/745 o essere legittimamente immessi sul mercato "
        "ai sensi dell'art. 120 del medesimo Regolamento, come modificato dal Regolamento (UE) 2023/607, e risultare iscritti "
        "alla Banca dati dei dispositivi medici del Ministero della Salute con il relativo numero di repertorio.",
    ])
    A("Avvalimento e subappalto", [
        f"Ai sensi dell'art. {'89' if old else '104'} del {lx} l'operatore economico può dimostrare il possesso dei requisiti di "
        "capacità tecnica avvalendosi dei requisiti di altri soggetti, allegando il contratto di avvalimento.",
        "Il subappalto è ammesso limitatamente ai servizi accessori di trasporto e consegna, previa indicazione in sede di "
        "offerta delle prestazioni che si intendono subappaltare.",
    ])
    A("Garanzia provvisoria e contributo ANAC", [
        f"L'offerta è corredata da una garanzia provvisoria pari al 2% del valore a base d'asta del lotto cui si partecipa, "
        f"sotto forma di cauzione o di fideiussione, ai sensi dell'art. {'93' if old else '106'} del {lx}. La fideiussione deve "
        "avere validità di almeno 180 giorni dalla data di presentazione dell'offerta e contenere la rinuncia al beneficio "
        "della preventiva escussione del debitore principale.",
        "L'importo della garanzia è ridotto nei casi previsti dalla norma, tra cui il possesso della certificazione del "
        "sistema di qualità; l'operatore che intende avvalersi della riduzione lo segnala nel DGUE e allega la relativa "
        "documentazione.",
        "I concorrenti effettuano il pagamento del contributo previsto dalla legge in favore dell'Autorità Nazionale "
        "Anticorruzione per ciascun lotto cui partecipano, secondo le modalità indicate sul portale dell'Autorità, a pena di "
        "esclusione.",
    ])
    A("Modalità di presentazione dell'offerta", [
        f"L'offerta e la documentazione relativa alla procedura devono essere presentate esclusivamente attraverso la "
        f"Piattaforma entro e non oltre le <b>ore 12:00 del {d_it(due)}</b>, a pena di irricevibilità.",
        "L'offerta è composta da tre buste telematiche: A - Documentazione amministrativa; B - Offerta tecnica; C - Offerta "
        "economica. Tutti i documenti per i quali è richiesta la sottoscrizione devono essere firmati digitalmente dal legale "
        "rappresentante o da un procuratore munito dei poteri necessari, in formato CAdES (.p7m) o PAdES.",
        "Busta A: domanda di partecipazione; DGUE; garanzia provvisoria e impegno del fideiussore; ricevuta del contributo "
        "ANAC; patto di integrità sottoscritto; eventuale documentazione di avvalimento e di raggruppamento.",
        "Busta B: relazione tecnica (massimo 20 facciate per lotto); schede tecniche dei prodotti offerti in lingua italiana; "
        "certificati CE/UE in corso di validità rilasciati dall'organismo notificato, ove previsti per la classe di rischio; "
        "dichiarazioni di conformità UE del fabbricante; elenco dei codici offerti con numero di repertorio e UDI-DI; "
        "eventuale campionatura nelle quantità indicate nel capitolato.",
        "Busta C: offerta economica redatta sul modello predisposto dall'Azienda, recante per ciascun codice il prezzo "
        "unitario offerto (fino a quattro cifre decimali), l'importo complessivo del lotto e il ribasso percentuale, nonché "
        "l'indicazione dei costi aziendali della manodopera e degli oneri della sicurezza aziendali.",
    ])
    A("Soccorso istruttorio", [
        f"Ai sensi dell'art. {'83, comma 9' if old else '101'} del {lx} le carenze di qualsiasi elemento formale della domanda "
        "possono essere sanate attraverso la procedura di soccorso istruttorio, con esclusione di quelle afferenti all'offerta "
        "tecnica ed economica. La stazione appaltante assegna un termine non inferiore a cinque e non superiore a dieci giorni "
        "perché siano rese, integrate o regolarizzate le dichiarazioni necessarie.",
        "La mancata presentazione della garanzia provvisoria è sanabile solo se la garanzia sia stata già costituita prima "
        "della scadenza del termine di presentazione dell'offerta.",
    ])
    if oepv:
        A("Criterio di aggiudicazione", [
            "L'appalto è aggiudicato per singolo lotto secondo il criterio dell'offerta economicamente più vantaggiosa "
            "individuata sulla base del miglior rapporto qualità/prezzo: offerta tecnica punti 70, offerta economica punti 30.",
            "Criteri tecnici: caratteristiche tecniche e qualitative dei dispositivi (fino a 35 punti); maneggevolezza e "
            "sicurezza per l'operatore e per il paziente, valutate anche mediante prova in uso (fino a 20 punti); servizi "
            "connessi: tempi di consegna, gestione delle urgenze, formazione, tracciabilità (fino a 15 punti).",
            "È prevista una soglia di sbarramento: sono escluse le offerte che non raggiungono 42 punti tecnici prima della "
            "riparametrazione. Il punteggio economico è attribuito con formula bilineare (coefficiente X = 0,90).",
        ])
    else:
        A("Criterio di aggiudicazione", [
            f"L'appalto è aggiudicato per singolo lotto con il criterio del minor prezzo ai sensi dell'art. "
            f"{'95, comma 4' if old else '108, comma 3'} del {lx}, trattandosi di forniture con caratteristiche standardizzate "
            "definite nel capitolato tecnico, previa verifica di conformità tecnica dei prodotti offerti.",
            "In caso di offerte uguali si procede mediante sorteggio in seduta pubblica telematica.",
        ])
    A("Svolgimento delle operazioni di gara", [
        f"La prima seduta pubblica telematica avrà luogo il giorno {d_it(seduta)} alle ore 10:00. Gli operatori possono "
        "seguire lo svolgimento delle sedute tramite la Piattaforma.",
        "Il seggio di gara verifica la documentazione amministrativa; la commissione giudicatrice, nominata dopo la scadenza "
        "del termine per la presentazione delle offerte, valuta le offerte tecniche in seduta riservata e procede quindi "
        "all'apertura delle offerte economiche.",
        f"La stazione appaltante valuta la congruità delle offerte che appaiono anormalmente basse ai sensi dell'art. "
        f"{'97' if old else '110'} del {lx}.",
    ])
    A("Aggiudicazione, verifiche e stipula del contratto", [
        "La proposta di aggiudicazione è approvata con provvedimento del dirigente competente. L'aggiudicazione diventa "
        "efficace dopo la verifica del possesso dei requisiti tramite il Fascicolo virtuale dell'operatore economico.",
        f"Prima della stipula l'aggiudicatario costituisce la garanzia definitiva di cui all'art. {'103' if old else '117'} del "
        f"{lx}, pari al 10% dell'importo contrattuale, e presenta la documentazione richiesta per la stipula. Il contratto è "
        "stipulato in modalità elettronica mediante scrittura privata.",
        "L'imposta di bollo sul contratto è assolta dall'aggiudicatario secondo la tabella di cui all'allegato I.4 del codice "
        "dei contratti pubblici." if not old else "Le spese contrattuali e l'imposta di bollo sono a carico dell'aggiudicatario.",
    ])
    A("Modalità di esecuzione: ordini e consegne", [
        "Gli ordini sono emessi esclusivamente in formato elettronico tramite il Nodo di Smistamento degli Ordini (NSO) ai "
        "sensi del D.M. 7 dicembre 2018 e successive modifiche. Non saranno riconosciute forniture prive di ordine emesso "
        "tramite NSO.",
        "Le consegne devono essere effettuate entro cinque giorni lavorativi dal ricevimento dell'ordine (48 ore per gli ordini "
        "urgenti), franco magazzino destinatario, dal lunedì al venerdì dalle ore 8:00 alle ore 13:00, accompagnate da "
        "documento di trasporto recante il numero d'ordine NSO, il CIG, il codice articolo, il numero di lotto e la data di "
        "scadenza di ciascun prodotto.",
        "Ciascuna unità di vendita deve riportare il codice UDI in formato leggibile dall'uomo e mediante tecnologia AIDC.",
    ] + (["I prodotti devono essere consegnati con una <b>validità residua non inferiore ai 2/3 della validità totale</b> "
          "dichiarata dal fabbricante. Consegne con validità residua inferiore potranno essere respinte o accettate "
          "solo previo assenso scritto della Farmacia, con obbligo di sostituzione dei prodotti non utilizzati prima della "
          "scadenza."] if gid in ("G1", "G3", "G7", "G8") else []))
    A("Revisione dei prezzi", [
        ("I prezzi sono fissi e invariabili per il primo anno di contratto. Successivamente, ai sensi dell'art. 106, comma 1, "
         "lett. a) del D.Lgs. 50/2016 e dell'art. 29 del D.L. 27 gennaio 2022, n. 4, è ammessa la revisione dei prezzi su "
         "istanza motivata dell'appaltatore, qualora la variazione dell'indice ISTAT dei prezzi alla produzione dei prodotti "
         "industriali, rilevata nell'anno precedente, sia superiore al 5% rispetto al prezzo originario; la compensazione è "
         "riconosciuta nella misura dell'80% della variazione eccedente il 5%.") if old else
        ("Ai sensi dell'art. 60 del D.Lgs. 36/2023 si dà luogo alla revisione dei prezzi qualora, nel corso dell'esecuzione, "
         "si verifichi una variazione del costo della fornitura, in aumento o in diminuzione, superiore al 5% dell'importo "
         "complessivo, misurata sulla base degli indici sintetici ISTAT dei prezzi alla produzione dell'industria. In tal "
         "caso i prezzi sono aggiornati nella misura dell'80% della variazione eccedente il 5%."),
        "L'istanza di revisione è trasmessa a mezzo PEC al RUP corredata della documentazione giustificativa. Fino "
        "all'adozione del provvedimento di accoglimento restano in vigore i prezzi di aggiudicazione. Le comunicazioni di "
        "aumento di listino del fabbricante non costituiscono di per sé titolo per la variazione dei prezzi contrattuali.",
    ])
    A("Fatturazione e pagamenti", [
        f"Le fatture devono essere trasmesse esclusivamente in formato elettronico tramite il Sistema di Interscambio "
        f"(FatturaPA) al codice univoco ufficio <b>{esc(e['codice_ipa'])}</b>, riportando obbligatoriamente il CIG del lotto, "
        f"gli estremi dell'ordine NSO (DatiOrdineAcquisto), i riferimenti dei documenti di trasporto e, per ciascuna riga, il "
        f"numero di repertorio del dispositivo (CodiceTipo DMX) e il lotto. Le fatture prive di tali elementi saranno "
        f"rifiutate.",
        "Ai sensi dell'art. 17-ter del D.P.R. 633/1972 l'Azienda applica la scissione dei pagamenti (split payment): l'IVA "
        "esposta in fattura è versata direttamente all'Erario.",
        "Il pagamento è effettuato entro sessanta giorni dal ricevimento della fattura, ai sensi del D.Lgs. 231/2002, previa "
        "verifica della regolarità della fornitura e del DURC.",
        "L'appaltatore assume gli obblighi di tracciabilità dei flussi finanziari di cui alla Legge 13 agosto 2010, n. 136, "
        "comunicando gli estremi del conto corrente dedicato e le generalità delle persone delegate ad operare su di esso.",
    ])
    A("Obblighi in materia di dispositivi medici e vigilanza", [
        "Il fornitore garantisce per tutta la durata contrattuale la validità delle certificazioni CE/UE dei dispositivi forniti "
        "e si impegna a comunicare tempestivamente alla Farmacia ogni variazione, sospensione, ritiro o scadenza delle stesse, "
        "nonché ogni modifica dei codici di repertorio.",
        "In caso di avvisi di sicurezza (FSN), azioni correttive di sicurezza (FSCA) o richiami, il fornitore ne dà comunicazione "
        "via PEC alla Farmacia e al referente aziendale per la vigilanza entro 24 ore dalla ricezione da parte del fabbricante, "
        "indicando i lotti coinvolti e le quantità consegnate all'Azienda, e provvede al ritiro e alla sostituzione senza oneri.",
    ])
    A("Penali e risoluzione", [
        "Per ogni giorno lavorativo di ritardo nella consegna è applicata una penale pari all'1 per mille dell'importo "
        "dell'ordine, fino a un massimo del 10% dell'importo contrattuale.",
        "La consegna di prodotti non conformi, privi di lotto o con validità residua inferiore a quella richiesta comporta la "
        "sostituzione entro tre giorni lavorativi e l'applicazione di una penale pari al 2% del valore della merce contestata.",
        f"L'Azienda può risolvere il contratto nei casi previsti dall'art. {'108' if old else '122'} del {lx} e in caso di "
        "reiterati inadempimenti contestati per iscritto.",
    ])
    A("Verifica di conformità e controlli in corso di esecuzione", [
        "Il Direttore dell'esecuzione del contratto (DEC) verifica la regolare esecuzione delle forniture mediante controlli "
        "a campione sulle consegne: corrispondenza tra ordine NSO, documento di trasporto e merce consegnata, integrità del "
        "confezionamento, leggibilità dell'etichettatura e dell'UDI, validità residua dei lotti.",
        "Le contestazioni sono comunicate per iscritto al fornitore, che può presentare le proprie controdeduzioni entro "
        "cinque giorni lavorativi. Le merci non conformi restano a disposizione del fornitore per il ritiro, che deve "
        "avvenire a sue spese entro dieci giorni lavorativi dalla contestazione.",
        "Con cadenza annuale il DEC redige una relazione sull'andamento del contratto, comprensiva delle non conformità "
        "rilevate, delle penali applicate e della valutazione delle prestazioni del fornitore.",
    ])
    A("Variazione dei prodotti in corso di contratto", [
        "Qualora nel corso della fornitura il fabbricante immetta sul mercato prodotti aggiornati o modificati, ovvero cessi "
        "la produzione di un codice aggiudicato, il fornitore propone per iscritto la sostituzione con un prodotto avente "
        "caratteristiche uguali o migliorative, allo stesso prezzo di aggiudicazione, allegando scheda tecnica, certificato "
        "CE/UE, dichiarazione di conformità e numero di repertorio.",
        "La sostituzione è efficace solo dopo l'autorizzazione scritta della Farmacia, sentite le unità operative "
        "utilizzatrici. In mancanza di prodotto equivalente l'Azienda può approvvigionarsi presso terzi addebitando al "
        "fornitore l'eventuale maggior costo.",
    ])
    A("Criteri ambientali minimi e imballaggi", [
        "Gli imballaggi secondari e terziari devono essere costituiti, ove tecnicamente possibile, da materiale riciclato e "
        "riciclabile, privi di PVC, e ridotti al minimo compatibile con la protezione del prodotto e la sicurezza del "
        "trasporto.",
        "Il fornitore si impegna a ritirare, a richiesta, gli imballaggi terziari (pallet, film estensibile) contestualmente "
        "alle consegne successive, senza oneri aggiuntivi per l'Azienda.",
    ])
    A("Responsabilità, assicurazione e sicurezza", [
        "Il fornitore è responsabile di ogni danno causato a persone o cose, sia dell'Azienda sia di terzi, in dipendenza "
        "dell'esecuzione della fornitura, e tiene indenne l'Azienda da ogni pretesa risarcitoria.",
        "A tal fine il fornitore dichiara di essere in possesso di una polizza di responsabilità civile verso terzi con "
        "massimale non inferiore a € 2.500.000,00 per sinistro, che copra anche i danni derivanti dai prodotti forniti, e si "
        "impegna a mantenerla in vigore per l'intera durata contrattuale.",
        "Il personale addetto alle consegne è tenuto al rispetto delle norme di sicurezza e delle disposizioni impartite dal "
        "personale del magazzino; il fornitore ha preso visione del documento informativo sui rischi presenti nelle aree di "
        "consegna.",
    ])
    A("Patto di integrità, codice di comportamento e conflitto di interessi", [
        "La partecipazione alla procedura comporta l'accettazione del patto di integrità adottato dall'Azienda, la cui "
        "violazione costituisce causa di esclusione dalla gara o di risoluzione del contratto.",
        "Il fornitore si impegna a osservare e a far osservare ai propri collaboratori gli obblighi di condotta previsti dal "
        "codice di comportamento dei dipendenti pubblici (D.P.R. 62/2013) e dal codice di comportamento aziendale, per quanto "
        "compatibili.",
        "Il fornitore dichiara l'insussistenza di rapporti di parentela o di affari con i dipendenti dell'Azienda coinvolti "
        "nella procedura e si impegna a segnalare tempestivamente ogni situazione di potenziale conflitto di interessi.",
    ])
    A("Riservatezza e proprietà dei dati di consumo", [
        "I dati relativi ai consumi, agli ordini e alle unità operative di destinazione sono di proprietà dell'Azienda e non "
        "possono essere utilizzati dal fornitore per finalità diverse dall'esecuzione del contratto.",
        "Il fornitore è tenuto a mantenere riservate le informazioni di cui venga a conoscenza nell'esecuzione del contratto "
        "e risponde dell'eventuale violazione da parte dei propri dipendenti e collaboratori.",
    ])
    A("Trattamento dei dati personali, accesso agli atti e foro competente", [
        "I dati raccolti sono trattati ai sensi del Regolamento (UE) 2016/679 esclusivamente nell'ambito della presente gara. "
        "Titolare del trattamento è l'Azienda.",
        "L'accesso agli atti è consentito nei limiti di cui alla normativa vigente; il concorrente indica in sede di offerta le "
        "parti dell'offerta tecnica che costituiscono segreti tecnici o commerciali, motivandone le ragioni.",
        f"Per le controversie derivanti dal contratto è competente il Foro di {FORO.get(e['provincia'], 'Bologna')}, rimanendo "
        f"esclusa la competenza arbitrale. Avverso gli atti della procedura è ammesso ricorso al TAR Emilia-Romagna.",
    ])
    story += [Spacer(1, 6 * mm),
              J(f"{esc(e['comune'])}, {d_it(pub - dt.timedelta(days=3))}", "j"),
              J(f"Il Direttore - {esc(ENTE_SERV[code])}<br/>{esc(DIRETTORE[code])}<br/><i>(documento firmato digitalmente ai "
                f"sensi del D.Lgs. 82/2005)</i>", "j")]
    # index at the top (after the lot table)
    idx = [J("<b>INDICE</b>", "j")] + [J(f"Art. {k} - {esc(t)}", "li") for k, t in enumerate(TITLES, 1)] + [
        J("Allegato 1 - Modello di domanda di partecipazione", "li"), J("Allegato 2 - Modello di offerta economica", "li"),
        PageBreak()]
    story[6:6] = idx
    # annex 1: application form
    story += [PageBreak(), J("ALLEGATO 1 - MODELLO DI DOMANDA DI PARTECIPAZIONE", "tit"),
              J(f"Spett.le {esc(e['ragione_sociale'])} - {esc(ENTE_SERV[code])}", "j"),
              J(f"<b>Oggetto: {esc(g['oggetto'])}</b>", "j"),
              J("Il sottoscritto ____________________________ nato a ________________ il ____/____/______, C.F. "
                "________________________, in qualità di ______________________ dell'operatore economico "
                "____________________________________, con sede legale in ______________________________, C.F. "
                "____________________ P.IVA ____________________, PEC ______________________________,", "j"),
              J("<b>CHIEDE</b> di partecipare alla procedura in oggetto per i seguenti lotti (barrare):", "j")]
    for l in lots:
        story.append(J(f"[ ] {lot_label(l)} - CIG {l['cig']} - {esc(l['descrizione'])}", "li"))
    story += [J("come: [ ] impresa singola [ ] mandataria di RTI [ ] mandante di RTI [ ] consorzio [ ] altro: ________", "j"),
              J("<b>DICHIARA</b> ai sensi degli artt. 46 e 47 del D.P.R. 445/2000:", "j")]
    for t in ["di accettare senza condizione o riserva alcuna tutte le norme e disposizioni contenute nella documentazione di gara;",
              "di aver preso piena conoscenza delle condizioni locali e di tutte le circostanze generali e particolari che possono "
              "influire sulla determinazione dell'offerta;", "di accettare il patto di integrità allegato alla documentazione di gara;",
              "di eleggere domicilio digitale all'indirizzo PEC sopra indicato per tutte le comunicazioni relative alla procedura;",
              "di essere informato che i dati personali raccolti saranno trattati esclusivamente nell'ambito della procedura;",
              "di [ ] autorizzare [ ] non autorizzare l'accesso integrale alla propria offerta tecnica, per le ragioni indicate in "
              "apposita dichiarazione motivata."]:
        story.append(J("- " + esc(t), "li"))
    story += [Spacer(1, 6 * mm), J("Luogo e data ______________________ Firma digitale del legale rappresentante", "j"),
              PageBreak(), J("ALLEGATO 2 - MODELLO DI OFFERTA ECONOMICA", "tit"),
              J("Da compilare per ciascun lotto cui si partecipa e firmare digitalmente. I prezzi unitari sono espressi in euro "
                "IVA esclusa con un massimo di quattro cifre decimali.", "j")]
    for l in lots:
        rows_ = [["Voce", "Descrizione", "Fabbisogno", "Prezzo unitario offerto", "Importo"]]
        for k, (it, q, _) in enumerate(lot_quantities(l), 1):
            rows_.append([f"{l['lotto']}.{k}", ART[it]["descrizione"].replace(", sterile", ""), qty_it(q), "", ""])
        rows_.append(["", "Importo complessivo offerto / ribasso % sull'importo a base d'asta", "", "", ""])
        story += [J(f"<b>{lot_label(l)} - CIG {l['cig']}</b>", "j"),
                  grid(rows_, [14 * mm, 88 * mm, 22 * mm, 26 * mm, 22 * mm], right=(2,), font=8), Spacer(1, 3 * mm)]
    story.append(J("Costi della manodopera: € ______________ Oneri aziendali della sicurezza: € ______________", "j"))
    return story


UO_BY_FAMILY = {
    "Cateteri venosi centrali e PICC": ["Terapia Intensiva Generale", "Cardioanestesia", "Ematologia", "Oncologia - Day Hospital", "Nefrologia e Dialisi"],
    "Cateteri venosi periferici": ["Pronto Soccorso", "Medicina Interna", "Chirurgia Generale", "Pediatria", "Ortopedia e Traumatologia", "Geriatria"],
    "Viti per osteosintesi": ["Blocco Operatorio Ortopedia I", "Blocco Operatorio Ortopedia II", "Traumatologia d'urgenza", "Chirurgia della mano"],
    "Placche per osteosintesi": ["Blocco Operatorio Ortopedia I", "Blocco Operatorio Ortopedia II", "Traumatologia d'urgenza", "Chirurgia della mano"],
    "Medicazioni": ["Assistenza Domiciliare Integrata", "Ambulatori Vulnologici", "Medicina Interna", "Lungodegenza", "Chirurgia Generale"],
    "Suturatrici meccaniche": ["Chirurgia Generale e d'Urgenza", "Chirurgia Toracica", "Chirurgia Colorettale", "Ginecologia"],
    "Circuiti e accessori per anestesia": ["Blocco Operatorio Centrale", "Terapia Intensiva", "Sala Parto", "Endoscopia"],
    "Siringhe": ["Medicina Interna", "Chirurgia Generale", "Pronto Soccorso", "Pediatria", "Terapia Intensiva", "Oncologia"],
    "Aghi ipodermici": ["Medicina Interna", "Chirurgia Generale", "Pronto Soccorso", "Ambulatori", "Terapia Intensiva"],
    "Accessori per infusione": ["Terapia Intensiva", "Medicina Interna", "Oncologia", "Pronto Soccorso"],
    "Teli chirurgici": ["Blocco Operatorio Centrale", "Day Surgery", "Ortopedia", "Ostetricia e Ginecologia"],
    "Camici chirurgici": ["Blocco Operatorio Centrale", "Day Surgery", "Ortopedia", "Ostetricia e Ginecologia"],
}
STERIL = {"Cateteri venosi centrali e PICC": "ossido di etilene (EN ISO 11135)", "Cateteri venosi periferici": "ossido di etilene (EN ISO 11135)",
          "Viti per osteosintesi": "radiazioni gamma (EN ISO 11137-1)", "Placche per osteosintesi": "radiazioni gamma (EN ISO 11137-1)",
          "Medicazioni": "radiazioni gamma (EN ISO 11137-1)", "Suturatrici meccaniche": "ossido di etilene (EN ISO 11135)",
          "Circuiti e accessori per anestesia": "ossido di etilene (EN ISO 11135) per i codici sterili",
          "Siringhe": "ossido di etilene (EN ISO 11135)", "Aghi ipodermici": "radiazioni gamma (EN ISO 11137-1)",
          "Accessori per infusione": "ossido di etilene (EN ISO 11135)", "Teli chirurgici": "ossido di etilene (EN ISO 11135)",
          "Camici chirurgici": "ossido di etilene (EN ISO 11135)"}


def capitolato_story(gid):
    g = GARE[gid]
    code = g["ente"]
    e = ente(code)
    old = old_code(gid)
    lx = "D.Lgs. 50/2016" if old else "D.Lgs. 36/2023"
    lots = gara_lots(gid)
    enti = g["enti"].split("|")
    oepv = "economicamente più vantaggiosa" in g["procedura"]
    impl = gid == "G2"
    resid = gid in ("G1", "G3")
    story = [Spacer(1, 4 * mm), J("CAPITOLATO TECNICO E PRESTAZIONALE", "tit"), J(f"<b>{esc(g['oggetto'])}</b>", "sub"),
             J(f"Allegato al disciplinare di gara - Responsabile Unico del Progetto: {esc(g['rup'])}", "sub")]
    n = 0
    toc = []

    def A(title, paras):
        nonlocal n
        n += 1
        toc.append(f"Art. {n} - {title}")
        article(story, n, title, paras)

    A("Definizioni", [
        "Ai fini del presente capitolato si intende per: «Azienda» o «Stazione appaltante», " + esc(ente_name(code)) +
        (" quale capofila della procedura aggregata, e ciascuna Azienda aderente per i contratti di propria competenza" if len(enti) > 1 else "") +
        "; «Fornitore», l'operatore economico aggiudicatario di uno o più lotti; «Dispositivo», ciascun dispositivo medico "
        "oggetto di fornitura come identificato dal codice del fabbricante e dall'UDI-DI; «Ordinativo», l'ordine elettronico "
        "trasmesso tramite il Nodo di Smistamento degli Ordini (NSO); «UO», l'unità operativa utilizzatrice; «DEC», il "
        "direttore dell'esecuzione del contratto nominato dall'Azienda.",
        "I termini non definiti hanno il significato loro attribuito dal Regolamento (UE) 2017/745 (di seguito «MDR») e dal "
        f"{lx}."])
    rr0 = R("ctx", gid)
    beds = rr0.randint(380, 1450)
    pres = rr0.randint(2, 6)
    A("Contesto organizzativo", [
        f"{esc(ente_name(code))} assicura l'assistenza ospedaliera e territoriale attraverso {pres} presidi ospedalieri, per "
        f"complessivi {beds} posti letto, e una rete di servizi ambulatoriali e domiciliari. Nell'ultimo triennio le prestazioni "
        "chirurgiche e di terapia intensiva sono cresciute in misura moderata, mentre l'assistenza domiciliare ha registrato un "
        "incremento significativo, con conseguente aumento della quota di dispositivi consegnati alle sedi territoriali.",
        "La logistica dei beni sanitari è centralizzata presso il magazzino indicato all'art. sulle consegne, che rifornisce le "
        "unità operative con cadenza settimanale tramite sistema informatizzato di gestione delle scorte a lettura UDI. Le "
        "caratteristiche del confezionamento e dell'etichettatura richieste dal presente capitolato rispondono alle esigenze di "
        "tale sistema e sono pertanto da considerarsi essenziali.",
        "La fornitura è destinata a pazienti adulti e pediatrici; per le voci espressamente indicate è richiesta la "
        "disponibilità di misure pediatriche."])
    A("Oggetto della fornitura", [
        "Il presente capitolato disciplina le caratteristiche tecniche minime, le quantità presunte e le modalità di esecuzione "
        f"della fornitura in oggetto, suddivisa nei lotti di seguito elencati, per la durata di {months_txt(g['durata_mesi'])}.",
        "Le caratteristiche indicate come minime devono essere possedute, a pena di esclusione, da tutti i dispositivi offerti "
        "per il lotto. Il possesso di caratteristiche migliorative è valutato " + ("secondo i criteri di cui all'art. 21." if oepv else
        "ai soli fini della verifica di idoneità, essendo il lotto aggiudicato con il criterio del minor prezzo."),
        "La fornitura comprende i servizi connessi descritti negli articoli seguenti (consegna al piano, formazione, assistenza, "
        "gestione dei resi e delle azioni correttive di sicurezza), il cui costo si intende compreso nel prezzo offerto."])
    rows_ = [["Lotto", "CIG", "Descrizione", "Base d'asta (IVA escl.)"]]
    for l in lots:
        rows_.append([lot_label(l), l["cig"], l["descrizione"], eur(l["base_asta"])])
    story.append(grid(rows_, [18 * mm, 28 * mm, 84 * mm, 40 * mm], right=(3,), font=8.2))
    tot_b = sum(dec(l["base_asta"]) for l in lots)
    A("Durata, rinnovo e opzioni", [
        f"Il contratto ha durata di {months_txt(g['durata_mesi'])} decorrenti dalla data indicata nel contratto o, in caso di "
        "esecuzione anticipata, dal verbale di avvio dell'esecuzione.",
        "L'Azienda si riserva la facoltà di rinnovare il contratto, alle medesime condizioni, per un periodo massimo pari a "
        "dodici mesi, previa comunicazione al Fornitore almeno sessanta giorni prima della scadenza, nonché di prorogarlo per il "
        "tempo strettamente necessario alla conclusione della nuova procedura (proroga tecnica), per un massimo di sei mesi.",
        "Ai fini del calcolo del valore stimato dell'appalto, comprensivo delle opzioni di rinnovo, proroga e quinto d'obbligo, "
        "si fa riferimento al quadro economico riportato di seguito."])
    rows_ = [["Voce", "Importo (IVA esclusa)"],
             ["Importo a base d'asta per la durata contrattuale", eur(tot_b)],
             ["Opzione di rinnovo (12 mesi)", eur(m2(tot_b * 12 / int(g["durata_mesi"])))],
             ["Proroga tecnica (6 mesi)", eur(m2(tot_b * 6 / int(g["durata_mesi"])))],
             ["Quinto d'obbligo", eur(m2(tot_b / 5))],
             ["Oneri per la sicurezza da interferenze", eur(0)],
             ["Valore stimato complessivo dell'appalto",
              eur(m2(tot_b + tot_b * 12 / int(g["durata_mesi"]) + tot_b * 6 / int(g["durata_mesi"]) + tot_b / 5))]]
    story.append(grid(rows_, [110 * mm, 60 * mm], right=(1,), font=8.2))
    A("Prezzi e oneri compresi", [
        "I prezzi offerti sono comprensivi di ogni onere relativo al confezionamento, al trasporto, allo scarico e alla consegna "
        "al magazzino, alla formazione, all'assistenza, al ritiro degli imballaggi e alla gestione dei resi, nonché di ogni "
        "altro onere necessario all'esatto adempimento delle prestazioni.",
        "I prezzi restano fissi e invariabili per tutta la durata contrattuale, salva l'applicazione della clausola di revisione "
        "prevista dal disciplinare di gara, che opera solo al verificarsi delle condizioni ivi indicate e a seguito di "
        "provvedimento espresso dell'Azienda. Eventuali riduzioni dei prezzi di listino del fabbricante o di convenzioni "
        "regionali più favorevoli sono applicate automaticamente."])
    A("Quantità e fabbisogni presunti", [
        "Le quantità riportate negli articoli relativi a ciascun lotto sono stimate sulla base dei consumi storici dell'ultimo "
        "triennio e hanno valore puramente indicativo. Esse non impegnano l'Azienda, che ordinerà i soli quantitativi "
        "effettivamente necessari, e possono variare in aumento o in diminuzione entro il limite del quinto dell'importo "
        f"contrattuale ({'art. 106, c. 12, D.Lgs. 50/2016' if old else 'art. 120, c. 9, D.Lgs. 36/2023'}), senza che il Fornitore "
        "possa vantare indennizzi o modificare i prezzi.",
        "La ripartizione per unità operativa è fornita per consentire la pianificazione delle scorte e delle consegne; essa "
        "potrà variare in funzione dell'organizzazione aziendale."])
    for l in lots:
        items = l["articoli"].split("|")
        fams = []
        for it in items:
            if family(it) not in fams:
                fams.append(family(it))
        paras = [f"CIG {l['cig']} - importo a base d'asta {eur(l['base_asta'])} IVA esclusa, oneri per la sicurezza da "
                 "interferenze pari a zero.", "Caratteristiche tecniche minime, a pena di esclusione:"]
        for f in fams:
            for s in SPECS.get(f, []):
                paras.append(("li", "- " + esc(s)))
        paras.append(f"Metodo di sterilizzazione ammesso: {esc(STERIL.get(fams[0], 'come dichiarato dal fabbricante'))}. "
                     "Validità totale minima del prodotto: 36 mesi dalla data di produzione.")
        A(f"{lot_label(l)} - {l['descrizione']}", paras)
        qs = lot_quantities(l)
        rows_ = [["Voce", "Descrizione", "CND", "Classe", "U.M.", "Fabbisogno presunto", "Prezzo unit. base d'asta"]]
        for k, (it, q, p) in enumerate(qs, 1):
            a = ART[it]
            rows_.append([f"{l['lotto']}.{k}", a["descrizione"].replace(", sterile", ""), a["cnd"], a["classe"],
                          "pz" if a["um"] == "PZ" else "conf.", qty_it(q), price_it(base_unit(l, it))])
        story.append(grid(rows_, [11 * mm, 66 * mm, 19 * mm, 12 * mm, 10 * mm, 24 * mm, 28 * mm], right=(5, 6), font=7.6))
        story.append(Spacer(1, 2 * mm))
        uos = UO_BY_FAMILY.get(fams[0], ["Blocco Operatorio", "Degenze", "Ambulatori"])
        rr = R("uo", gid, l["lotto"])
        w = [rr.uniform(0.5, 1.5) for _ in uos]
        rows_ = [["Unità operativa"] + [f"Voce {l['lotto']}.{k}" for k in range(1, len(qs) + 1)]]
        for u, wi in zip(uos, w):
            rows_.append([u] + [qty_it(int(q * wi / sum(w))) for (_, q, _) in qs])
        story.append(J(f"Ripartizione indicativa del fabbisogno del {lot_label(l).lower()} per unità operativa (quantità per l'intera durata):", "j"))
        wcol = (170 * mm - 52 * mm) / max(1, len(qs))
        story.append(grid(rows_, [52 * mm] + [wcol] * len(qs), right=tuple(range(1, len(qs) + 1)), font=7.4))
        story.append(Spacer(1, 2 * mm))
    A("Schede dei requisiti per voce", [
        "Per ciascuna voce di capitolato sono riportati i requisiti minimi e le modalità con cui la commissione ne verifica il "
        "possesso. La mancanza di un requisito minimo comporta l'esclusione dell'offerta per il lotto."])
    for l in lots:
        for k, it in enumerate(l["articoli"].split("|"), 1):
            a_ = ART[it]
            fam = family(it)
            req = [("Descrizione", a_["descrizione"], "Scheda tecnica"),
                   ("Classe di rischio MDR", f"Classe {a_['classe']} o superiore secondo l'allegato VIII", "Dichiarazione di conformità UE"),
                   ("Classificazione CND", a_["cnd"], "Banca dati del Ministero della Salute"),
                   ("Registrazione", "Iscrizione al Repertorio dei Dispositivi Medici", "Numero di repertorio in offerta"),
                   ("Sterilità", "Sterile, monouso" if a_["sterile"] == "true" else "Non sterile, monouso", "Etichetta e IFU"),
                   ("Sterilizzazione", STERIL.get(fam, "come da scheda") if a_["sterile"] == "true" else "Non applicabile", "Certificato / IFU"),
                   ("Validità totale", f"Non inferiore a {min(int(a_['vita_utile_mesi']), 36)} mesi", "Scheda tecnica"),
                   ("Lattice e DEHP", "Assenti nei componenti a contatto con il paziente", "Dichiarazione del fabbricante"),
                   ("Confezionamento", "Singolo, con apertura asettica; multipli fino a " + str(int(a_["confezione"]) * 10) + " pezzi", "Campionatura"),
                   ("UDI", "UDI-DI su confezione primaria e secondaria, formato HRI e AIDC", "Campionatura"),
                   ("Unità di misura d'ordine", "Pezzo" if a_["um"] == "PZ" else "Confezione da 100 pezzi", "Offerta economica")]
            story.append(J(f"<b>Voce {l['lotto']}.{k} - {esc(a_['descrizione'].replace(', sterile', ''))}</b>", "j"))
            story.append(grid([["Requisito", "Valore minimo richiesto", "Verifica"]] + [list(x) for x in req],
                              [38 * mm, 92 * mm, 40 * mm], font=7.6))
            story.append(Spacer(1, 2 * mm))
    A("Requisiti regolatori dei dispositivi", [
        "Tutti i dispositivi offerti devono essere conformi all'MDR e recare la marcatura CE seguita, ove previsto, dal numero "
        "di identificazione dell'organismo notificato. Il Fornitore produce, per ciascun codice, la dichiarazione di conformità "
        "UE del fabbricante e il certificato in corso di validità rilasciato dall'organismo notificato, con l'indicazione dei "
        "dispositivi coperti.",
        "Per i dispositivi immessi sul mercato in forza di un certificato rilasciato ai sensi della Direttiva 93/42/CEE, il "
        "Fornitore documenta il ricorrere delle condizioni di cui all'art. 120, paragrafi 2 e 3, dell'MDR, come modificato dal "
        "Reg. (UE) 2023/607, mediante dichiarazione del fabbricante e lettera di conferma dell'organismo notificato.",
        "I dispositivi devono essere registrati nella Banca dati dei dispositivi medici del Ministero della Salute con il "
        "relativo numero di repertorio e la classificazione CND. Il numero di repertorio va riportato in offerta, sui documenti "
        "di trasporto e sulle fatture elettroniche (campo CodiceArticolo, tipo DM1).",
        "Il Fornitore, in qualità di distributore, adempie agli obblighi di cui all'art. 14 dell'MDR e garantisce che, per "
        "tutta la durata contrattuale, i dispositivi consegnati siano coperti da certificati validi. La scadenza, la "
        "sospensione o il ritiro di un certificato, anche parziale, devono essere comunicati all'Azienda via PEC entro cinque "
        "giorni lavorativi dalla conoscenza; in tal caso le consegne del dispositivo interessato sono sospese fino alla "
        "presentazione del nuovo certificato o alla sostituzione con un prodotto equivalente autorizzato dall'Azienda."])
    A("Documentazione tecnica da produrre in offerta", [
        "Per ciascun codice offerto il concorrente produce, in lingua italiana o con traduzione:"] +
        [("li", f"- {x}") for x in [
            "scheda tecnica del fabbricante con materiali, dimensioni, metodo di sterilizzazione e validità totale;",
            "dichiarazione di conformità UE e certificato dell'organismo notificato in corso di validità;",
            "istruzioni per l'uso ed etichetta del confezionamento primario e secondario;",
            "scheda di sicurezza ove pertinente e dichiarazione di assenza di lattice e di ftalati (DEHP);",
            "dichiarazione recante numero di repertorio, CND, classe di rischio, UDI-DI e Basic UDI-DI;",
            "tabella di corrispondenza tra le voci del capitolato e i codici offerti, con evidenza delle caratteristiche migliorative."]])
    A("Confezionamento", [
        "I dispositivi devono essere confezionati singolarmente in involucri che ne garantiscano la sterilità fino alla data di "
        "scadenza e consentano un'apertura asettica. Le confezioni secondarie (multipli) devono essere integre, pulite e "
        "facilmente stoccabili su scaffalature standard; il numero di pezzi per confezione è indicato in offerta.",
        "Gli imballi di trasporto devono riportare all'esterno descrizione, codice, lotto, scadenza e quantità contenuta, "
        "e non devono superare il peso di 15 kg per collo."])
    A("Etichettatura e istruzioni per l'uso", [
        "L'etichetta riporta in lingua italiana le informazioni di cui all'allegato I, capo III, dell'MDR: denominazione, "
        "codice, lotto, data di scadenza, metodo di sterilizzazione, simboli conformi alla EN ISO 15223-1, nome e indirizzo del "
        "fabbricante e del mandatario, ove presente.",
        "Le istruzioni per l'uso sono fornite in lingua italiana, anche in formato elettronico nei casi consentiti dal Reg. "
        "di esecuzione (UE) 2021/2226; il Fornitore ne garantisce la disponibilità per tutta la durata contrattuale."])
    A("Identificazione univoca (UDI) e tracciabilità", [
        "Ogni livello di confezionamento reca il supporto UDI in formato leggibile dall'uomo (HRI) e a lettura automatica "
        "(AIDC), conforme al sistema di attribuzione GS1, HIBCC o ICCBBA.",
        "Il Fornitore garantisce la tracciabilità di ciascun lotto fino alla UO destinataria e conserva i dati per almeno dieci "
        "anni (quindici per i dispositivi impiantabili). Su richiesta dell'Azienda fornisce, entro 24 ore, l'elenco dei lotti "
        "consegnati in un intervallo di date, con DDT, quantità e destinazione."
        + (" Per i dispositivi impiantabili sono fornite le etichette adesive di tracciabilità per la cartella clinica e la "
           "tessera per il paziente di cui all'art. 18 dell'MDR." if impl else "")])
    A("Modalità e termini di consegna", [
        "Le consegne sono effettuate a cura, rischio e spese del Fornitore (porto franco) presso: " + esc(e["luogo_consegna"]) +
        ", nei giorni feriali dal lunedì al venerdì dalle ore 8:00 alle ore 13:00, salvo diverso accordo con il magazzino.",
        "Il termine di consegna ordinario è di cinque giorni lavorativi dalla ricezione dell'ordinativo NSO; per le richieste "
        "urgenti, segnalate come tali nell'ordinativo, il termine è di 48 ore. Le consegne parziali sono ammesse solo se "
        "preventivamente comunicate e non danno diritto a spese aggiuntive.",
        "Ogni consegna è accompagnata da documento di trasporto che riporta numero e data dell'ordinativo NSO, CIG, codice "
        "dell'Azienda e del fabbricante, numero di repertorio, lotto, data di scadenza e quantità. La firma per ricevuta non "
        "costituisce accettazione della merce, che resta subordinata alla verifica quali-quantitativa."])
    A("Validità residua dei prodotti", [
        ("Al momento della consegna i dispositivi devono avere una validità residua non inferiore ai due terzi della validità "
         "totale. Le consegne che non rispettano tale requisito possono essere respinte; se accettate per esigenze cliniche, "
         "il Fornitore è tenuto a sostituire senza oneri le unità non utilizzate entro la scadenza.") if resid else
        ("Al momento della consegna i dispositivi devono avere una validità residua non inferiore a dodici mesi; eventuali "
         "deroghe sono preventivamente autorizzate dalla Farmacia.")])
    A("Conto deposito", [
        ("Per i lotti di dispositivi impiantabili il Fornitore costituisce, senza oneri per l'Azienda, un conto deposito presso "
         "il blocco operatorio, composto dalle misure e dai codici concordati con i chirurghi utilizzatori. Il reintegro è "
         "effettuato entro 48 ore dalla comunicazione di utilizzo; l'ordinativo e la fattura sono emessi a utilizzo avvenuto, "
         "sulla base del verbale di impianto. Il Fornitore effettua un inventario congiunto con cadenza trimestrale.") if impl else
        "Per i lotti oggetto del presente capitolato non è previsto il conto deposito. L'Azienda si riserva di richiederlo per "
        "singoli codici a basso consumo, alle medesime condizioni economiche."])
    A("Formazione del personale", [
        "All'avvio della fornitura e ad ogni variazione di prodotto il Fornitore organizza, senza oneri, sessioni di formazione "
        "per il personale sanitario delle UO utilizzatrici, in orari concordati e con rilascio di materiale didattico in lingua "
        "italiana. La formazione è erogata da personale qualificato del Fornitore o del fabbricante.",
        "Le sessioni sono registrate con foglio firme trasmesso al DEC entro dieci giorni."])
    A("Assistenza tecnica e referenti", [
        "Il Fornitore indica un referente commerciale, un referente per la logistica e un referente per la vigilanza, "
        "raggiungibili nei giorni lavorativi dalle 8:30 alle 17:30, con recapiti telefonici e PEC.",
        "Il Fornitore trasmette al DEC, con cadenza trimestrale, un report dei consumi per UO e per codice, in formato "
        "elettronico elaborabile."])
    A("Non conformità, reclami e resi", [
        "In caso di non conformità quantitativa o qualitativa, o di difetti riscontrati in uso, l'Azienda invia segnalazione "
        "scritta al Fornitore, che provvede al ritiro e alla sostituzione entro tre giorni lavorativi, senza oneri.",
        "Il Fornitore trasmette entro trenta giorni l'esito dell'indagine del fabbricante sui reclami tecnici. Le merci respinte "
        "sono ritirate a cura e spese del Fornitore; l'Azienda non risponde dei prodotti non ritirati entro quindici giorni."])
    A("Vigilanza, avvisi di sicurezza e richiami", [
        "Il Fornitore comunica all'Azienda, via PEC alla Farmacia e al referente aziendale per la dispositivo-vigilanza, ogni "
        "avviso di sicurezza (FSN), azione correttiva di sicurezza (FSCA) o richiamo riguardante i dispositivi forniti, entro "
        "24 ore dalla ricezione, allegando l'elenco dei lotti consegnati all'Azienda con le relative quantità e i DDT.",
        "Il Fornitore ritira e sostituisce senza oneri le unità interessate ed emette nota di credito per quelle non "
        "sostituibili. La mancata o tardiva comunicazione costituisce grave inadempimento."])
    A("Ordinativi tramite NSO", [
        "Gli ordinativi sono emessi esclusivamente in formato elettronico tramite il Nodo di Smistamento degli Ordini (NSO), ai "
        "sensi del D.M. 7 dicembre 2018 e successive modificazioni. Il Fornitore è tenuto a dotarsi, prima della stipula, di un "
        "punto di accesso o di un intermediario abilitato e a comunicare il proprio identificativo.",
        "Il Fornitore non può dare esecuzione a ordini ricevuti con modalità diverse, salvo i casi di urgenza documentata, "
        "regolarizzati con ordinativo NSO entro due giorni lavorativi. L'identificativo dell'ordinativo è riportato nel DDT e "
        "nella fattura elettronica."])
    A("Fatturazione e pagamenti", [
        "Le fatture sono emesse in formato elettronico (FatturaPA) e trasmesse tramite il Sistema di Interscambio al codice "
        f"univoco ufficio indicato nell'ordinativo; per la presente Azienda il codice è {e['codice_ipa']}.",
        "A pena di rifiuto, ciascuna fattura riporta: il CIG del lotto, gli estremi dell'ordinativo NSO nel blocco "
        "DatiOrdineAcquisto, i riferimenti dei DDT, il numero di repertorio di ciascun dispositivo (CodiceArticolo, tipo DM1) e "
        "il lotto. Si applica la scissione dei pagamenti di cui all'art. 17-ter del D.P.R. 633/1972.",
        "I pagamenti sono disposti entro 60 giorni dal ricevimento della fattura, previa verifica della regolarità contributiva "
        "e della conformità della fornitura; il termine è sospeso in caso di contestazione."])
    A("Gestione delle carenze e prodotti sostitutivi", [
        "In caso di temporanea indisponibilità di un dispositivo, il Fornitore ne dà comunicazione scritta all'Azienda con "
        "almeno dieci giorni di anticipo, indicando la durata prevista e proponendo un prodotto equivalente, che può essere "
        "fornito solo previa autorizzazione della Farmacia e allo stesso prezzo di aggiudicazione.",
        "In mancanza, l'Azienda può approvvigionarsi presso terzi addebitando al Fornitore la differenza di prezzo e le spese "
        "sostenute, oltre all'applicazione delle penali."])
    A("Criteri ambientali minimi e sostenibilità", [
        "Gli imballaggi sono costituiti, ove tecnicamente possibile, da materiali riciclabili e monomateriale; è vietato "
        "l'utilizzo di imballaggi in PVC. Il Fornitore ritira a propria cura gli imballaggi terziari e i pallet.",
        "Il Fornitore privilegia modalità di trasporto a basso impatto ambientale e consegne aggregate, compatibilmente con i "
        "termini di consegna previsti."])
    A("Sicurezza e interferenze", [
        "Le attività di consegna al magazzino non comportano rischi da interferenza tali da richiedere la redazione del DUVRI; "
        "gli oneri per la sicurezza da interferenze sono pertanto pari a zero. Il personale del Fornitore che accede ai locali "
        "aziendali è munito di tessera di riconoscimento e rispetta le procedure di sicurezza dell'Azienda.",
        "Per le attività di formazione e di gestione del conto deposito all'interno dei reparti il Fornitore riceve "
        "l'informativa sui rischi specifici di cui all'art. 26 del D.Lgs. 81/2008."])
    A("Aggiornamento tecnologico e variazioni di prodotto", [
        "Qualora in corso di contratto il fabbricante immetta sul mercato versioni migliorative dei dispositivi aggiudicati, il "
        "Fornitore può proporne la sostituzione alle medesime condizioni economiche, previa valutazione e autorizzazione "
        "scritta dell'Azienda. Non sono ammesse variazioni unilaterali di codice, di fabbricante o di confezionamento."])
    A("Garanzia e responsabilità per danno da prodotto", [
        "Il Fornitore garantisce che i dispositivi sono esenti da vizi e difetti di fabbricazione e idonei all'uso cui sono "
        "destinati, per tutta la loro validità. La garanzia comprende la sostituzione gratuita dei dispositivi difettosi e il "
        "risarcimento dei danni conseguenti.",
        "Il Fornitore risponde nei confronti dell'Azienda e dei terzi dei danni derivanti dai dispositivi forniti ai sensi degli "
        "artt. 114 e seguenti del D.Lgs. 206/2005, ferma la responsabilità solidale con il fabbricante prevista dall'art. 10 "
        "dell'MDR, e mantiene idonea copertura assicurativa per la responsabilità civile prodotti."])
    A("Sorveglianza post-commercializzazione e obblighi informativi", [
        "Il Fornitore collabora con l'Azienda e con il fabbricante nelle attività di sorveglianza post-commercializzazione, "
        "trasmettendo senza ritardo le segnalazioni di incidente e di reclamo ricevute dalle unità operative e fornendo i "
        "campioni e le informazioni necessari alle indagini.",
        "Su richiesta, il Fornitore mette a disposizione la sintesi relativa alla sicurezza e alla prestazione clinica (SSCP) "
        "per i dispositivi impiantabili e di classe III, e i rapporti periodici di aggiornamento sulla sicurezza (PSUR) nei "
        "limiti in cui il fabbricante ne consenta la divulgazione.",
        "Il Fornitore comunica entro trenta giorni ogni modifica rilevante dei dati di registrazione del dispositivo nella "
        "Banca dati nazionale e in EUDAMED."])
    A("Verifica di conformità", [
        "Il DEC verifica la regolare esecuzione della fornitura mediante controlli a campione sulle consegne, sulla "
        "documentazione di trasporto e sulle fatture. Al termine di ciascun anno contrattuale è redatto il certificato di "
        "verifica di conformità, presupposto per lo svincolo progressivo della garanzia definitiva."])
    rows_ = [["Inadempimento", "Penale"]]
    for a_, b_ in [("Ritardo nella consegna ordinaria", "1 per mille dell'importo dell'ordinativo per ogni giorno lavorativo di ritardo"),
                   ("Ritardo nella consegna urgente", "2 per mille dell'importo dell'ordinativo per ogni giorno di ritardo, minimo € 100,00"),
                   ("Consegna di prodotti non conformi o con validità residua insufficiente", "€ 250,00 per consegna, oltre alla sostituzione"),
                   ("Mancata o tardiva comunicazione di avvisi di sicurezza o di variazioni dei certificati", "€ 1.000,00 per evento"),
                   ("Mancata formazione o reportistica", "€ 300,00 per evento"),
                   ("Fattura priva dei dati obbligatori (CIG, NSO, DDT, repertorio)", "Rifiuto della fattura senza penale; sospensione dei termini di pagamento")]:
        rows_.append([a_, b_])
    A("Penali", ["In caso di inadempimento sono applicate, previa contestazione scritta e valutazione delle controdeduzioni "
                 "del Fornitore, le penali indicate nella tabella seguente. L'importo complessivo delle penali non può superare "
                 "il 10% dell'importo contrattuale; il superamento costituisce causa di risoluzione."])
    story.append(grid(rows_, [95 * mm, 75 * mm], font=8))
    if oepv:
        A("Criteri di valutazione dell'offerta tecnica", [
            "L'offerta tecnica è valutata dalla commissione giudicatrice sulla base dei criteri e sub-criteri seguenti, per un "
            "massimo di 70 punti; i restanti 30 punti sono attribuiti all'offerta economica con la formula indicata nel "
            "disciplinare. È prevista una soglia di sbarramento di 42 punti sul punteggio tecnico, prima della "
            "riparametrazione."])
        crit = [("Qualità dei materiali e caratteristiche costruttive rispetto all'uso clinico", "D", 18),
                ("Sicurezza per l'operatore e per il paziente (dispositivi di sicurezza, assenza di lattice e DEHP)", "D", 14),
                ("Maneggevolezza e prova in uso sulla campionatura", "D", 12),
                ("Completezza della gamma e delle misure offerte", "Q", 8),
                ("Confezionamento, etichettatura e leggibilità dell'UDI", "D", 6),
                ("Formazione, assistenza e servizi logistici aggiuntivi", "D", 6),
                ("Certificazioni ambientali e sostenibilità del confezionamento (CAM)", "T", 6)]
        rows_ = [["Criterio", "Tipo", "Punti max"]] + [[a_, b_, str(c_)] for a_, b_, c_ in crit] + [["Totale offerta tecnica", "", "70"]]
        story.append(grid(rows_, [130 * mm, 15 * mm, 25 * mm], right=(2,), font=8))
        story.append(J("D = discrezionale (coefficienti da 0 a 1 attribuiti dai commissari), Q = quantitativo, T = tabellare.", "j"))
    A("Campionatura", ["Ai fini della verifica di conformità e della prova in uso, i concorrenti consegnano, entro il termine "
                       "indicato dalla stazione appaltante, campionatura gratuita pari a 10 pezzi per ciascun codice offerto, "
                       "presso il magazzino indicato, con bolla recante la dicitura «Campionatura gara» e il riferimento al "
                       "lotto. La campionatura non viene restituita."])
    A("Prova in uso", [
        "La commissione può disporre una prova in uso della campionatura presso una o più unità operative individuate "
        "dall'Azienda, per un periodo non superiore a quindici giorni. La prova è condotta dal personale sanitario secondo una "
        "scheda di valutazione predisposta dalla commissione, che considera la maneggevolezza, la sicurezza per l'operatore, la "
        "qualità del confezionamento e la rispondenza alle caratteristiche dichiarate.",
        "Le schede di valutazione, firmate dai responsabili delle unità operative, sono acquisite agli atti della commissione. "
        "Il concorrente può assistere all'avvio della prova per illustrare il corretto utilizzo dei dispositivi, ma non può "
        "interferire con le valutazioni."])
    A("Trasporto e conservazione", [
        "Il Fornitore garantisce che il trasporto e lo stoccaggio dei dispositivi, dal fabbricante fino alla consegna, avvengano "
        "nel rispetto delle condizioni di conservazione indicate dal fabbricante, in particolare per temperatura e umidità, e "
        "conserva per almeno due anni la registrazione delle condizioni di stoccaggio del proprio magazzino.",
        "I mezzi di trasporto devono essere idonei, puliti e tali da evitare danneggiamenti agli imballi. Le consegne con "
        "imballi danneggiati o bagnati possono essere respinte o accettate con riserva, annotata sul documento di trasporto.",
        "Il Fornitore indica in offerta il proprio magazzino di riferimento e il vettore incaricato, e comunica ogni variazione."])
    A("Riservatezza e trattamento dei dati", [
        "Il Fornitore mantiene riservati i dati e le informazioni di cui viene a conoscenza nell'esecuzione del contratto. Per "
        "le attività che comportano il trattamento di dati personali (in particolare i dati di tracciabilità dei dispositivi "
        "impiantati) il Fornitore è nominato responsabile del trattamento ai sensi dell'art. 28 del Reg. (UE) 2016/679."])
    A("Rinvio", [f"Per quanto non previsto dal presente capitolato si rinvia al disciplinare di gara, al {lx}, al codice "
                 "civile e alla normativa di settore."])
    story += [Spacer(1, 6 * mm), J(f"Il Responsabile Unico del Progetto<br/>{esc(g['rup'])}", "j"), PageBreak(),
              J("ALLEGATO 1 - SCHEMA DI SCHEDA TECNICA RIEPILOGATIVA", "tit"),
              J("Da compilare per ciascun codice offerto e allegare all'offerta tecnica.", "sub")]
    rows_ = [["Campo", "Contenuto richiesto"]] + [[a_, b_] for a_, b_ in [
        ("Lotto / voce", "Numero del lotto e della voce del capitolato"), ("Denominazione commerciale", "Come da etichetta"),
        ("Codice del fabbricante (REF)", ""), ("Fabbricante e mandatario", "Ragione sociale e indirizzo"),
        ("Classe di rischio e regola di classificazione", "Ai sensi dell'allegato VIII MDR"), ("CND", ""),
        ("Numero di repertorio", "Banca dati del Ministero della Salute"), ("Basic UDI-DI / UDI-DI", ""),
        ("Organismo notificato e certificato", "Numero, data di emissione e di scadenza"),
        ("Materiali", "Componenti a contatto con il paziente"), ("Lattice / DEHP", "Presenza o assenza"),
        ("Sterilizzazione", "Metodo e norma di riferimento"), ("Validità totale", "Mesi dalla produzione"),
        ("Confezionamento", "Pezzi per confezione primaria e secondaria"), ("Condizioni di conservazione", "Temperatura e umidità"),
        ("Caratteristiche migliorative", "Rispetto ai requisiti minimi")]]
    story.append(grid(rows_, [60 * mm, 110 * mm], font=8.2))
    story += [Spacer(1, 6 * mm), J("ALLEGATO 2 - SEDI DI UTILIZZO E RIFERIMENTI LOGISTICI", "tit")]
    rr1 = R("sedi", gid)
    rows_ = [["Sede", "Tipologia", "Posti letto", "Rifornimento"]]
    tot_b = 0
    names = ["Presidio Ospedaliero principale", "Ospedale di comunità", "Presidio Ospedaliero Nord", "Presidio Ospedaliero Sud",
             "Casa della Comunità", "Polo ambulatoriale"]
    for k in range(pres):
        b_ = beds // pres + (beds % pres if k == 0 else 0)
        tot_b += b_
        rows_.append([f"{names[k]}", ["Ospedale per acuti", "Ospedale di comunità", "Ospedale per acuti", "Ospedale per acuti",
                                      "Struttura territoriale", "Struttura ambulatoriale"][k], str(b_),
                      ["Settimanale", "Quindicinale", "Settimanale", "Settimanale", "Quindicinale", "Mensile"][k]])
    rows_.append(["Totale", "", str(tot_b), ""])
    story.append(grid(rows_, [62 * mm, 48 * mm, 25 * mm, 35 * mm], right=(2,), font=8.2))
    story.append(J(f"Tutte le consegne del Fornitore sono effettuate al magazzino centralizzato: {esc(e['luogo_consegna'])}. "
                   "La distribuzione alle sedi è a cura dell'Azienda.", "j"))
    story += [Spacer(1, 6 * mm), J("ALLEGATO 3 - MODELLO DI VERBALE DI NON CONFORMITÀ", "tit")]
    rows_ = [["Campo", "Da compilare a cura dell'Azienda"]] + [[a_, ""] for a_ in [
        "Numero e data del verbale", "Unità operativa / magazzino che rileva la non conformità", "Fornitore", "CIG e lotto di gara",
        "Ordinativo NSO e DDT di riferimento", "Codice articolo, REF e numero di repertorio", "Lotto e data di scadenza",
        "Quantità interessata", "Tipo di non conformità (quantitativa, qualitativa, documentale, validità residua, imballo)",
        "Descrizione dettagliata e documentazione fotografica", "Eventuale incidente o mancato incidente (sì / no)",
        "Richiesta al Fornitore (sostituzione, ritiro, nota di credito, indagine)", "Termine assegnato",
        "Firma del rilevatore e del DEC", "Riscontro del Fornitore e data di chiusura"]]
    story.append(grid(rows_, [80 * mm, 90 * mm], font=8.2))
    return story


def _build(path, story, code, title, when, ref="", scan=False, seed=None):
    kw = dict(title=title, author=ente_name(code), creator="Microsoft Word - Microsoft 365", on_page=ente_page(code, ref),
              margins=(20, 20, 32, 22), page_numbers="Pagina {p} di {n}")
    if scan:
        D.scan_story(path, story, seed or path, when=when, **kw)
    else:
        D.build_pdf(path, story, **kw)
    return path


def disciplinare_bytes(gid):
    g = GARE[gid]
    return D.pdf_bytes(disciplinare_story(gid), title=f"Disciplinare di gara - {g['oggetto'][:60]}", author=ente_name(g["ente"]),
                       creator="Microsoft Word - Microsoft 365", on_page=ente_page(g["ente"]), margins=(20, 20, 32, 22),
                       page_numbers="Pagina {p} di {n}")


# ------------------------------------------------------------------ Medivalle's economic offer
def offer_story(gid, l):
    g = GARE[gid]
    e = ente(g["ente"])
    S = SH
    story = [Spacer(1, 2 * mm),
             J(f"Spett.le {esc(e['ragione_sociale'])}<br/>{esc(ENTE_SERV[g['ente']])}<br/>{esc(e['indirizzo'])} - "
               f"{esc(e['cap'])} {esc(e['comune'])} ({esc(e['provincia'])})", "j", S),
             Spacer(1, 3 * mm),
             J(f"<b>OGGETTO: {esc(g['oggetto'])} - {lot_label(l)} \"{esc(l['descrizione'])}\" - CIG {l['cig']}. "
               f"OFFERTA ECONOMICA.</b>", "j", S),
             J(f"Il sottoscritto {esc(ALESSANDRO['name'])}, nato a Bologna il 14/03/1971, C.F. {CF_LR}, in qualità di legale "
               f"rappresentante (Amministratore Delegato) di {esc(RAGIONE)}, con sede legale in {esc(SEDE_TXT)}, C.F. e "
               f"P.IVA {PIVA}, iscritta al Registro delle Imprese di Bologna, REA {REA}, PEC {esc(PEC_ADDR)},", "j", S),
             J("<b>OFFRE</b>", "c", S),
             J("per la fornitura dei dispositivi di seguito elencati i seguenti prezzi unitari, IVA esclusa, comprensivi di ogni "
               "onere di trasporto, consegna e servizi connessi previsti dal capitolato tecnico:", "j", S)]
    qs = lot_quantities(l)
    rows_ = [["Voce", "Codice offerto / REF", "Descrizione", "Rep. n.", "Fabbisogno", "Prezzo unit.", "Importo"]]
    tot = Decimal("0")
    for k, (it, q, p) in enumerate(qs, 1):
        a = ART[it]
        imp = m2(Decimal(q) * p)
        tot += imp
        rows_.append([f"{l['lotto']}.{k}", f"{it}\n{a['ref']}", a["descrizione"], a["repertorio"], qty_it(q), price_it(p),
                      num_it(imp)])
    rows_.append(["", "", "Importo complessivo offerto per il lotto (IVA esclusa)", "", "", "", num_it(tot)])
    story.append(grid(rows_, [11 * mm, 27 * mm, 62 * mm, 16 * mm, 19 * mm, 17 * mm, 22 * mm], right=(4, 5, 6), font=7.4, S=S))
    vat = {ART[it]["aliquota_iva"] for it, _, _ in qs}
    story += [Spacer(1, 3 * mm),
              J(f"Ribasso percentuale unico sull'importo a base d'asta del lotto ({eur(l['base_asta'])}): "
                f"<b>{num_it(dec(l['ribasso_pct']))}%</b>.", "j", S),
              J(f"Aliquota IVA applicabile: {', '.join(sorted(v + '%' for v in vat))}. Costi aziendali della manodopera "
                f"stimati per l'esecuzione: {eur(m2(tot * Decimal('0.031')))}; oneri aziendali per la sicurezza: "
                f"{eur(m2(tot * Decimal('0.0025')))}.", "j", S),
              J("Il sottoscritto dichiara che l'offerta è vincolante per 180 giorni dalla scadenza del termine per la "
                "presentazione delle offerte, di aver preso conoscenza di tutte le condizioni contrattuali e di aver "
                "giudicato i prezzi offerti remunerativi e tali da consentire l'offerta medesima; dichiara altresì che i "
                "dispositivi offerti sono iscritti al Repertorio dei dispositivi medici con i numeri sopra indicati.", "j", S),
              Spacer(1, 6 * mm),
              J(f"Bologna, {d_it(dd(g['scadenza_offerte']) - dt.timedelta(days=2))}", "j", S),
              J(f"{esc(RAGIONE)}<br/>Il Legale Rappresentante<br/>{esc(ALESSANDRO['name'])}<br/>"
                f"<i>Documento sottoscritto con firma digitale ai sensi del D.Lgs. 82/2005</i>", "j", S)]
    return story


def offer_pdf(gid, l):
    return D.pdf_bytes(offer_story(gid, l), title=f"Offerta economica {lot_label(l)} CIG {l['cig']}", author=ALESSANDRO["name"],
                       creator="Microsoft Word - Microsoft 365", on_page=medivalle_letterhead("Ufficio Gare"),
                       margins=(18, 18, 32, 22), page_numbers="Pag. {p} di {n}")


# ------------------------------------------------------------------ award decision
def aggiudicazione_story(gid):
    g = GARE[gid]
    code = g["ente"]
    e = ente(code)
    lots = gara_lots(gid)
    dta = dd(g["aggiudicazione"])
    atto = g["atto"]
    old = old_code(gid)
    lx = "D.Lgs. 50/2016" if old else "D.Lgs. 36/2023"
    story = [Spacer(1, 3 * mm), J(esc(atto.upper()), "tit"),
             J(f"<b>OGGETTO: {esc(g['oggetto'])}. AGGIUDICAZIONE.</b>", "sub"),
             J(f"IL DIRETTORE DEL {esc(ENTE_SERV[code].upper())}", "c"),
             J("<b>Premesso che:</b>", "j"),
             J(f"- con determinazione a contrarre è stata indetta {esc(g['procedura'].split(',')[0].lower())} per la "
               f"{esc(g['oggetto'][0].lower() + g['oggetto'][1:])}, suddivisa in {len(lots)} {'lotto' if len(lots) == 1 else 'lotti'}, "
               f"con termine di presentazione delle offerte fissato alle ore 12:00 del {d_it(g['scadenza_offerte'])};", "li"),
             J(f"- la procedura è stata svolta interamente in modalità telematica e il RUP è {esc(g['rup'])};", "li"),
             J(f"- {'la commissione giudicatrice' if 'vantaggiosa' in g['procedura'] else 'il seggio di gara'} ha concluso i "
               f"propri lavori come risulta dai verbali agli atti, formulando le proposte di aggiudicazione per ciascun lotto;", "li"),
             J(f"- sono state completate con esito positivo le verifiche sul possesso dei requisiti in capo agli aggiudicatari "
               f"tramite il Fascicolo virtuale dell'operatore economico;", "li"),
             J(f"<b>Visti</b> il {lx}, il Regolamento aziendale per l'acquisizione di beni e servizi e il bilancio economico "
               f"preventivo aziendale;", "j"),
             J("<b>DETERMINA</b>", "c")]
    k = 0
    for l in lots:
        k += 1
        if l["esito"] == "aggiudicato":
            story.append(J(f"{k}. di aggiudicare il <b>{lot_label(l)} - {esc(l['descrizione'])}</b> (CIG {l['cig']}) alla "
                           f"ditta <b>{esc(RAGIONE)}</b>, C.F. e P.IVA {PIVA}, con sede in {esc(SEDE['comune'])}, che ha "
                           f"offerto un ribasso del {num_it(dec(l['ribasso_pct']))}% sull'importo a base d'asta di "
                           f"{eur(l['base_asta'])}, per un importo contrattuale complessivo di <b>{eur(l['importo_aggiudicato'])}</b> "
                           f"IVA esclusa, per la durata di {months_txt(g['durata_mesi'])};", "j"))
        else:
            rr = R("winner", gid, l["lotto"])
            other = rr.choice(["Biomedical Line Italia S.r.l.", "Sanidistribuzioni S.p.A.", "Vascular Access Europe S.r.l."])
            story.append(J(f"{k}. di aggiudicare il <b>{lot_label(l)} - {esc(l['descrizione'])}</b> (CIG {l['cig']}) alla "
                           f"ditta {esc(other)}, prima classificata in graduatoria;", "j"))
    k += 1
    story += [J(f"{k}. di dare atto che la presente aggiudicazione è efficace ai sensi dell'art. {'32, comma 7' if old else '17, comma 5'} "
                f"del {lx} e che la decorrenza della fornitura è fissata al {d_it(g['decorrenza'])};", "j"),
              J(f"{k + 1}. di nominare quale Direttore dell'esecuzione del contratto (DEC) il/la {esc(e['contatto'])}, "
                f"{esc(e['ruolo_contatto'])};", "j"),
              J(f"{k + 2}. di dare atto che la spesa derivante dal presente provvedimento trova copertura sul conto economico "
                f"«Dispositivi medici» dei bilanci di competenza degli esercizi interessati;", "j"),
              J(f"{k + 3}. di disporre la comunicazione del presente provvedimento ai concorrenti ai sensi dell'art. "
                f"{'76' if old else '90'} del {lx} e la pubblicazione sul profilo del committente, sezione Amministrazione "
                f"trasparente.", "j")]
    if len(g["enti"].split("|")) > 1:
        story.append(J(f"{k + 4}. di dare atto che {esc(ente_name(g['enti'].split('|')[1]))} stipulerà un proprio contratto "
                       f"attuativo con CIG derivato per i quantitativi di propria competenza.", "j"))
    story += [Spacer(1, 6 * mm), J(f"{esc(e['comune'])}, {d_it(dta)}", "j"),
              J(f"Il Direttore<br/>{esc(DIRETTORE[code])}<br/><i>(firmato digitalmente)</i>", "j")]
    return story


def aggiudicazione_bytes(gid):
    g = GARE[gid]
    return D.pdf_bytes(aggiudicazione_story(gid), title=g["atto"], author=ente_name(g["ente"]),
                       creator="Sistema documentale aziendale", on_page=ente_page(g["ente"], g["atto"]),
                       margins=(22, 20, 32, 22), page_numbers="Pagina {p} di {n}")


# ------------------------------------------------------------------ supply contract (one per ente, with its lots)
def contract_story(gid, code, signed_scan=False):
    g = GARE[gid]
    e = ente(code)
    cts = sorted([c for c in CTR.values() if c["gara"] == gid and c["cliente"] == code], key=lambda c: c["lotto"])
    old = old_code(gid)
    lx = "D.Lgs. 50/2016" if old else "D.Lgs. 36/2023"
    tot = sum(dec(c["importo_massimo"]) for c in cts)
    rep = R("rep", gid, code).randint(800, 2400)
    stip = dd(cts[0]["decorrenza"]) - dt.timedelta(days=R("stip", gid, code).randint(9, 20))
    story = [Spacer(1, 2 * mm), J(f"CONTRATTO DI FORNITURA - REP. N. {rep}/{stip.year}", "tit"),
             J(f"<b>{esc(g['oggetto'])}</b>", "sub"),
             J("<b>TRA</b>", "c"),
             J(f"<b>{esc(e['ragione_sociale'])}</b>, con sede legale in {esc(e['indirizzo'])}, {esc(e['cap'])} "
               f"{esc(e['comune'])} ({esc(e['provincia'])}), C.F. e P.IVA {e['partita_iva']}, rappresentata dal "
               f"{esc(DIRETTORE[code])}, Direttore del {esc(ENTE_SERV[code])}, a ciò autorizzato in forza dei poteri "
               f"conferiti con deliberazione del Direttore Generale, di seguito «Azienda»;", "j"),
             J("<b>E</b>", "c"),
             J(f"<b>{esc(RAGIONE)}</b>, con sede legale in {esc(SEDE_TXT)}, C.F. e P.IVA {PIVA}, REA {REA}, rappresentata da "
               f"{esc(ALESSANDRO['name'])}, nato a Bologna il 14/03/1971, C.F. {CF_LR}, in qualità di Amministratore Delegato "
               f"e legale rappresentante, di seguito «Fornitore»;", "j"),
             J("<b>PREMESSO CHE</b>", "c"),
             J(f"- con {esc(g['atto'])} la fornitura in oggetto è stata aggiudicata al Fornitore per i lotti di seguito "
               f"indicati{' per la quota di competenza della presente Azienda, che aderisce alla procedura aggregata' if code != g['ente'] else ''};", "li"),
             J("- il Fornitore ha costituito la garanzia definitiva e prodotto la documentazione richiesta per la stipula;", "li"),
             J("- sono state effettuate con esito positivo le verifiche di legge, ivi compresa l'informazione antimafia ove dovuta;", "li"),
             J("<b>SI CONVIENE E SI STIPULA QUANTO SEGUE</b>", "c")]
    n = 0

    def A(title, paras):
        nonlocal n
        n += 1
        article(story, n, title, paras)

    A("Premesse e documenti contrattuali", ["Le premesse costituiscono parte integrante e sostanziale del presente contratto.",
                                            "Fanno parte del contratto, anche se non materialmente allegati e depositati agli atti "
                                            "dell'Azienda, i seguenti documenti, che il Fornitore dichiara di conoscere e accettare:",
                                            ("li", "a) il disciplinare di gara e i relativi allegati;"),
                                            ("li", "b) il capitolato tecnico e prestazionale;"),
                                            ("li", "c) i chiarimenti pubblicati sulla piattaforma telematica nel corso della procedura;"),
                                            ("li", "d) l'offerta tecnica e l'offerta economica presentate dal Fornitore;"),
                                            ("li", f"e) il provvedimento di aggiudicazione ({esc(g['atto'])});"),
                                            ("li", "f) il patto di integrità sottoscritto in sede di gara;"),
                                            ("li", "g) la garanzia definitiva e le polizze assicurative previste dal presente contratto."),
                                            "In caso di contrasto prevalgono, nell'ordine, il presente contratto, il capitolato "
                                            "tecnico, il disciplinare di gara e l'offerta del Fornitore, salvo che quest'ultima "
                                            "contenga condizioni migliorative per l'Azienda."])
    A("Definizioni", ["Ai fini del presente contratto si intende per «DEC» il direttore dell'esecuzione del contratto nominato "
                      "dall'Azienda; per «Ordinativo» l'ordine elettronico trasmesso tramite il Nodo di Smistamento degli Ordini "
                      "(NSO); per «Dispositivi» i dispositivi medici di cui all'Allegato A, identificati dal codice del "
                      "fabbricante, dal numero di repertorio e dall'UDI-DI; per «Luoghi di consegna» i magazzini di cui "
                      "all'Allegato B."])
    rows_ = [["Lotto", "CIG", "Descrizione", "Importo contrattuale (IVA esclusa)"]]
    for c in cts:
        l = next(x for x in GLOT if x["gara"] == gid and x["lotto"] == c["lotto"])
        rows_.append([lot_label(l), c["cig"] + (f"\n(CIG padre {c['cig_padre']})" if c["cig_padre"] else ""), l["descrizione"],
                      eur(c["importo_massimo"])])
    A("Oggetto e importo", [f"L'Azienda affida al Fornitore, che accetta, la fornitura dei dispositivi medici di cui ai lotti "
                            f"sotto indicati, per un importo complessivo massimo di <b>{eur(tot)}</b> IVA esclusa, ai prezzi "
                            f"unitari riportati nell'Allegato A."])
    story.append(grid(rows_, [18 * mm, 32 * mm, 80 * mm, 42 * mm], right=(3,), font=8.2))
    A("Durata", [f"Il contratto ha durata di {months_txt(g['durata_mesi'])} con decorrenza dal {d_it(cts[0]['decorrenza'])} e "
                 f"scadenza al {d_it(cts[0]['scadenza'])}, fatta salva la facoltà di rinnovo e di proroga tecnica prevista "
                 f"dai documenti di gara."])
    A("Opzioni, quinto d'obbligo e proroga tecnica", [
        f"L'Azienda si riserva la facoltà di incrementare o ridurre le prestazioni fino a concorrenza di un quinto dell'importo "
        f"contrattuale, alle stesse condizioni ({'art. 106, c. 12, D.Lgs. 50/2016' if old else 'art. 120, c. 9, D.Lgs. 36/2023'}). "
        "Il Fornitore non può far valere il diritto alla risoluzione del contratto.",
        "Alla scadenza, nelle more dell'individuazione del nuovo contraente, il Fornitore è tenuto a proseguire la fornitura "
        "alle medesime condizioni per il tempo strettamente necessario, comunque non superiore a sei mesi (proroga tecnica).",
        "Le quantità indicate nei documenti di gara sono presunte: il Fornitore è tenuto a eseguire gli ordinativi nei limiti "
        "dell'importo contrattuale, senza diritto a quantitativi minimi garantiti."])
    A("Direttore dell'esecuzione e referenti", [
        f"L'Azienda nomina quale direttore dell'esecuzione del contratto il {esc(g['rup'])} o suo delegato, che cura i rapporti con "
        "il Fornitore, verifica la regolare esecuzione e contesta gli inadempimenti.",
        f"Il Fornitore indica quale referente contrattuale {esc(CHIARA['name'])} (Ufficio Gare, gare@medivalle-forniture.it) e "
        f"quale referente per la dispositivo-vigilanza {esc(ELENA['name'])} (Responsabile Qualità e Regolatorio, "
        "qualita@medivalle-forniture.it). Ogni variazione dei referenti è comunicata via PEC."])
    A("Ordini, consegne e documenti di trasporto", [
        "Gli ordini sono trasmessi esclusivamente tramite NSO; il Fornitore non può dare corso a ordini pervenuti con altre "
        "modalità. Le consegne avvengono entro cinque giorni lavorativi (48 ore per le urgenze) presso il magazzino indicato "
        f"nell'ordine: {esc(e['luogo_consegna'])}.",
        "Il documento di trasporto riporta numero d'ordine NSO, CIG, codici articolo, lotti, date di scadenza e quantità."]
        + (["Il Fornitore garantisce una validità residua dei prodotti non inferiore ai 2/3 della validità totale al momento "
            "della consegna."] if any(c["residual_life_min"] for c in cts) else []))
    A("Prezzi e revisione", ["I prezzi unitari di cui all'Allegato A sono comprensivi di ogni onere e restano fissi per la "
                             "durata contrattuale, salvo la revisione disciplinata dal disciplinare di gara "
                             f"({'art. 106 D.Lgs. 50/2016 e art. 29 D.L. 4/2022' if old else 'art. 60 D.Lgs. 36/2023'}), "
                             "che opera esclusivamente a seguito di provvedimento espresso dell'Azienda."])
    A("Fatturazione e pagamenti", [
        f"Le fatture sono emesse in formato elettronico al codice univoco ufficio {e['codice_ipa']} e riportano CIG, estremi "
        f"dell'ordine NSO e dei DDT, numero di repertorio e lotto di ciascun dispositivo. Si applica lo split payment "
        f"(art. 17-ter D.P.R. 633/1972).",
        "Il pagamento avviene entro 60 giorni dal ricevimento della fattura, previa verifica di regolarità contributiva. In caso "
        "di ritardo sono dovuti gli interessi moratori nella misura di cui al D.Lgs. 231/2002."])
    A("Tracciabilità dei flussi finanziari", [
        f"Il Fornitore assume gli obblighi di cui alla Legge 136/2010 e indica quale conto corrente dedicato il conto IBAN "
        f"{fmt_iban(BANK1['iban'])} presso {esc(BANK1['nome'])}, sul quale è delegato ad operare {esc(ALESSANDRO['name'])}. "
        f"Il mancato utilizzo del bonifico bancario o postale costituisce causa di risoluzione del contratto.",
        "Ciascuna transazione riporta il CIG del lotto di riferimento. Il Fornitore comunica entro sette giorni ogni variazione "
        "del conto dedicato e delle persone delegate ad operare su di esso.",
        "Il Fornitore inserisce nei contratti con i propri subcontraenti, a pena di nullità, la clausola con cui ciascuno di essi "
        "assume gli obblighi di tracciabilità, e informa l'Azienda e la Prefettura dell'eventuale inadempimento della controparte."])
    A("Garanzia definitiva", [f"A garanzia degli obblighi assunti il Fornitore ha costituito garanzia definitiva mediante "
                              f"polizza fideiussoria n. {R('pol', gid, code).randint(100000, 999999)}/{stip.year} per un importo "
                              f"di {eur(m2(tot * Decimal('0.05')))}, ridotto ai sensi di legge per il possesso della "
                              f"certificazione di qualità.",
                              "La garanzia copre l'adempimento di tutte le obbligazioni contrattuali, il risarcimento dei danni "
                              "derivanti dall'inadempimento e il rimborso delle somme pagate in più rispetto alle risultanze "
                              "della liquidazione finale; essa prevede la rinuncia al beneficio della preventiva escussione del "
                              "debitore principale e l'operatività entro quindici giorni a semplice richiesta scritta.",
                              "La garanzia è progressivamente svincolata a misura dell'avanzamento dell'esecuzione, nel limite "
                              "massimo dell'80% dell'importo iniziale; il residuo è svincolato all'emissione del certificato di "
                              "verifica di conformità finale. Il Fornitore reintegra la garanzia escussa entro dieci giorni."])
    A("Vigilanza, certificazioni e avvisi di sicurezza", [
        "Il Fornitore garantisce la validità delle certificazioni CE/UE dei dispositivi per l'intera durata contrattuale e "
        "comunica senza ritardo ogni variazione, sospensione o scadenza delle stesse.",
        "Gli avvisi di sicurezza e i richiami sono comunicati via PEC alla Farmacia entro 24 ore dalla ricezione, con "
        "l'elenco dei lotti e delle quantità consegnate all'Azienda."])
    A("Sospensione dell'esecuzione", [
        "L'Azienda può sospendere l'esecuzione del contratto, in tutto o in parte, per ragioni di pubblico interesse o per "
        "circostanze speciali che impediscono temporaneamente la regolare esecuzione, dandone comunicazione via PEC al Fornitore "
        "con l'indicazione delle ragioni e della durata presunta. La sospensione non dà diritto a indennizzi.",
        "Il Fornitore non può sospendere unilateralmente le consegne, neppure in caso di ritardo nei pagamenti, salvo quanto "
        "previsto dall'art. 1460 c.c. e previa diffida."])
    A("Carenze di prodotto e dispositivi equivalenti", [
        "In caso di indisponibilità temporanea di un dispositivo il Fornitore lo comunica con almeno dieci giorni di anticipo e "
        "propone un dispositivo equivalente, fornito solo previa autorizzazione scritta della Farmacia, allo stesso prezzo. "
        "In mancanza l'Azienda può acquistare presso terzi con addebito al Fornitore della differenza di prezzo."])
    A("Regolarità contributiva e intervento sostitutivo", [
        "Il pagamento è subordinato all'acquisizione del documento unico di regolarità contributiva (DURC) in corso di validità. "
        "In caso di inadempienza contributiva l'Azienda trattiene l'importo corrispondente e lo versa direttamente agli enti "
        "previdenziali e assicurativi.",
        "Per pagamenti superiori a € 5.000,00 l'Azienda effettua la verifica di cui all'art. 48-bis del D.P.R. 602/1973 presso "
        "l'Agenzia delle Entrate-Riscossione."])
    A("Assicurazioni", [
        "Il Fornitore dichiara di essere titolare di polizza di responsabilità civile verso terzi (RCT) e responsabilità civile "
        "prodotti (RCP) con primaria compagnia, con massimale unico non inferiore a € 5.000.000,00 per sinistro, e si impegna a "
        "mantenerla in vigore per tutta la durata del contratto e a trasmetterne copia delle quietanze di rinnovo.",
        "La polizza copre anche i danni derivanti da dispositivi difettosi distribuiti dal Fornitore, fatto salvo il diritto di "
        "rivalsa nei confronti del fabbricante."])
    A("Verifica di conformità e accettazione della merce", [
        "La firma apposta sul documento di trasporto attesta la sola consegna dei colli. L'accettazione della merce è "
        "subordinata alla verifica quali-quantitativa effettuata dal magazzino e dalla Farmacia entro trenta giorni dalla "
        "consegna; i vizi occulti possono essere contestati anche successivamente, entro i termini di legge.",
        "Al termine di ciascun anno contrattuale il DEC rilascia il certificato di verifica di conformità."])
    A("Obblighi del Fornitore", [
        "Il Fornitore esegue la fornitura a regola d'arte, con organizzazione di mezzi propri e a proprio rischio, nel rispetto "
        "delle norme in materia di lavoro, previdenza, sicurezza (D.Lgs. 81/2008) e tutela ambientale.",
        "Il Fornitore mantiene per tutta la durata del contratto i requisiti di ordine generale e speciale dichiarati in gara, "
        "la certificazione del sistema di gestione per la qualità e la registrazione come distributore di dispositivi medici.",
        "Il Fornitore risponde dei danni causati a persone o cose nell'esecuzione del contratto e mantiene in vigore una "
        "polizza di responsabilità civile verso terzi e prodotti con massimale non inferiore a € 5.000.000,00 per sinistro."])
    A("Penali", ["Per i ritardi e gli inadempimenti si applicano le penali indicate nell'Allegato C, previa contestazione scritta "
                 "via PEC e assegnazione di un termine non inferiore a cinque giorni per le controdeduzioni.",
                 "Le penali sono compensate con i crediti del Fornitore o escusse sulla garanzia definitiva. L'importo "
                 "complessivo delle penali non può superare il 10% dell'importo contrattuale."])
    A("Risoluzione del contratto", [
        f"Oltre ai casi previsti dall'art. {'108' if old else '122'} del {lx}, l'Azienda può risolvere il contratto ai sensi "
        "dell'art. 1456 c.c., mediante comunicazione PEC, nei seguenti casi:",
        ("li", "a) applicazione di penali per un importo superiore al 10% dell'importo contrattuale;"),
        ("li", "b) consegna reiterata di dispositivi non conformi o privi di certificazione valida;"),
        ("li", "c) mancata comunicazione di avvisi di sicurezza o di variazioni dei certificati;"),
        ("li", "d) violazione degli obblighi di tracciabilità dei flussi finanziari;"),
        ("li", "e) perdita dei requisiti di ordine generale o violazione del patto di integrità;"),
        ("li", "f) cessione del contratto o subappalto non autorizzato."),
        "In caso di risoluzione l'Azienda incamera la garanzia definitiva e si riserva di affidare la fornitura al concorrente "
        "che segue in graduatoria, addebitando al Fornitore i maggiori costi sostenuti."])
    A("Recesso", [f"L'Azienda può recedere dal contratto in qualunque momento ai sensi dell'art. {'109' if old else '123'} del "
                  f"{lx}, con preavviso di almeno venti giorni, pagando le prestazioni eseguite e il decimo dell'importo delle "
                  "prestazioni non eseguite.",
                  "L'Azienda può altresì recedere qualora intervenga l'attivazione di una convenzione regionale o nazionale per "
                  "i medesimi dispositivi a condizioni più vantaggiose, salvo che il Fornitore accetti di adeguarsi."])
    A("Subappalto e cessione del contratto", ["È vietata la cessione, anche parziale, del contratto a pena di nullità. Il "
                                              "subappalto è ammesso nei limiti dichiarati in sede di offerta per i soli servizi "
                                              "di trasporto e consegna, previa autorizzazione dell'Azienda."])
    A("Cessione dei crediti", ["La cessione dei crediti derivanti dal presente contratto è ammessa nel rispetto dell'art. 106, "
                               "c. 13, D.Lgs. 50/2016 ovvero dell'art. 120, c. 12, D.Lgs. 36/2023 e della L. 52/1991; essa è "
                               "efficace se notificata all'Azienda e da questa non rifiutata entro 45 giorni. Il cessionario è "
                               "tenuto al rispetto degli obblighi di tracciabilità."])
    A("Riservatezza e trattamento dei dati personali", [
        "Il Fornitore mantiene riservate le informazioni di cui viene a conoscenza. Per i trattamenti di dati personali "
        "connessi alla tracciabilità dei dispositivi il Fornitore è designato responsabile del trattamento ai sensi dell'art. 28 "
        "del Reg. (UE) 2016/679, con atto separato che costituisce parte integrante del contratto."])
    A("Codice di comportamento, anticorruzione e pantouflage", [
        "Il Fornitore si impegna a rispettare e a far rispettare ai propri collaboratori gli obblighi di condotta previsti dal "
        "codice di comportamento dei dipendenti dell'Azienda e dal patto di integrità sottoscritto in sede di gara.",
        "Il Fornitore dichiara di non aver concluso contratti di lavoro subordinato o autonomo e di non aver attribuito "
        "incarichi a ex dipendenti dell'Azienda che abbiano esercitato poteri autoritativi o negoziali nei suoi confronti nel "
        "triennio successivo alla cessazione del rapporto (art. 53, c. 16-ter, D.Lgs. 165/2001)."])
    A("Comunicazioni", [f"Tutte le comunicazioni relative al contratto sono effettuate via PEC agli indirizzi {e['pec']} per "
                        f"l'Azienda e {PEC_ADDR} per il Fornitore. Le comunicazioni operative relative a ordini e consegne "
                        "possono avvenire tramite NSO e posta elettronica ordinaria."])
    A("Spese, imposta di bollo e registrazione", [f"Il presente contratto è stipulato in modalità elettronica e sottoscritto con "
                                                  f"firma digitale. L'imposta di bollo è a carico del Fornitore"
                                                  f"{', assolta in modo virtuale' if not old else ''}. Il contratto è soggetto "
                                                  "a registrazione solo in caso d'uso, ai sensi del D.P.R. 131/1986."])
    A("Foro competente", [f"Per ogni controversia relativa all'interpretazione e all'esecuzione del presente contratto è "
                          f"competente in via esclusiva il Foro di {FORO.get(e['provincia'], 'Bologna')}. È esclusa la "
                          "competenza arbitrale."])
    story += [CondPageBreak(60 * mm), Spacer(1, 4 * mm), J(f"{esc(e['comune'])}, {d_it(stip)}", "j")]
    if signed_scan:
        sig = D.Table([[J(f"Per l'Azienda<br/>{esc(DIRETTORE[code])}", "j"), J(f"Per il Fornitore<br/>{esc(ALESSANDRO['name'])}", "j")],
                       [D.Signature(f"{gid}{code}a"), D.Signature(f"{gid}{code}b")]], colWidths=[85 * mm, 85 * mm])
        story.append(sig)
    else:
        story.append(J(f"Per l'Azienda: {esc(DIRETTORE[code])} - Per il Fornitore: {esc(ALESSANDRO['name'])}<br/>"
                       f"<i>Documento informatico sottoscritto con firma digitale da entrambe le parti ai sensi dell'art. 24 "
                       f"del D.Lgs. 82/2005</i>", "j"))
    story += [PageBreak(), J("ALLEGATO A - PREZZI UNITARI DI AGGIUDICAZIONE", "tit")]
    rows_ = [["Lotto", "Codice", "REF fabbricante", "Descrizione", "Rep. n.", "Prezzo unitario €"]]
    for c in cts:
        for it in c["articoli"].split("|"):
            a = ART[it]
            rows_.append([c["lotto"], it, a["ref"], a["descrizione"], a["repertorio"], price_it(CPRICE[(c["id"], it)]["prezzo_aggiudicato"])])
    story.append(grid(rows_, [11 * mm, 27 * mm, 25 * mm, 73 * mm, 17 * mm, 21 * mm], right=(5,), font=7.5))
    story += [Spacer(1, 6 * mm), J("ALLEGATO B - LUOGHI DI CONSEGNA E REFERENTI", "tit")]
    rows_ = [["Voce", "Azienda", "Fornitore"],
             ["Luogo di consegna", e["luogo_consegna"], "-"],
             ["Orari di consegna", "Lunedì-venerdì 8:00-13:00", "-"],
             ["Ricezione ordinativi", "Nodo di Smistamento degli Ordini (NSO)", f"Codice destinatario NSO {PIVA}"],
             ["Fatturazione elettronica", f"Codice univoco ufficio {e['codice_ipa']}", f"P.IVA {PIVA}"],
             ["Referente contrattuale", f"{g['rup']} (DEC)", f"{CHIARA['name']} - gare@medivalle-forniture.it"],
             ["Dispositivo-vigilanza", "Referente aziendale per la vigilanza - Farmacia", f"{ELENA['name']} - qualita@medivalle-forniture.it"],
             ["Ordini e consegne", "Magazzino / Farmacia", f"Customer service - commerciale@medivalle-forniture.it - {TEL}"],
             ["PEC", e["pec"], PEC_ADDR]]
    story.append(grid(rows_, [42 * mm, 66 * mm, 66 * mm], font=8))
    story += [Spacer(1, 6 * mm), J("ALLEGATO C - PENALI", "tit")]
    rows_ = [["Inadempimento", "Penale"]] + [[a_, b_] for a_, b_ in [
        ("Ritardo nella consegna ordinaria (oltre 5 giorni lavorativi)", "1 per mille dell'importo dell'ordinativo per giorno lavorativo"),
        ("Ritardo nella consegna urgente (oltre 48 ore)", "2 per mille dell'importo dell'ordinativo per giorno, minimo € 100,00"),
        ("Consegna di dispositivi non conformi o con validità residua insufficiente", "€ 250,00 per consegna, oltre a ritiro e sostituzione"),
        ("Mancata comunicazione entro 24 ore di avvisi di sicurezza o richiami", "€ 1.000,00 per evento"),
        ("Mancata comunicazione di scadenza, sospensione o ritiro di un certificato", "€ 1.000,00 per evento"),
        ("Mancata sostituzione di prodotti difettosi entro 3 giorni lavorativi", "€ 150,00 per giorno di ritardo"),
        ("Mancata trasmissione della reportistica trimestrale dei consumi", "€ 300,00 per evento")]]
    story.append(grid(rows_, [100 * mm, 74 * mm], font=8))
    story += [CondPageBreak(90 * mm), Spacer(1, 6 * mm),
              J("ALLEGATO D - DICHIARAZIONE DI TRACCIABILITÀ DEI FLUSSI FINANZIARI (L. 136/2010)", "tit"),
              J(f"Il sottoscritto {esc(ALESSANDRO['name'])}, nato a Bologna il 14/03/1971, C.F. {CF_LR}, in qualità di legale "
                f"rappresentante di {esc(RAGIONE)}, C.F. e P.IVA {PIVA}, consapevole delle sanzioni previste dall'art. 76 del "
                "D.P.R. 445/2000 per le dichiarazioni mendaci,", "j"),
              J("<b>DICHIARA</b>", "c"),
              J(f"- che il conto corrente dedicato, anche in via non esclusiva, alle commesse pubbliche è il seguente: IBAN "
                f"{fmt_iban(BANK1['iban'])}, intestato a {esc(RAGIONE)}, presso {esc(BANK1['nome'])}, {esc(BANK1['filiale'])};", "li"),
              J(f"- che la persona delegata ad operare sul conto è {esc(ALESSANDRO['name'])}, C.F. {CF_LR}, e, in sua assenza, "
                f"{esc(P['mv02']['name'])}, Responsabile Amministrazione e Finanza;", "li"),
              J("- di assumere tutti gli obblighi di tracciabilità dei flussi finanziari di cui all'art. 3 della L. 136/2010 e "
                "di impegnarsi a comunicare tempestivamente ogni variazione dei dati sopra indicati.", "li"),
              J(f"{esc(SEDE['comune'])}, {d_it(stip)} - Documento sottoscritto con firma digitale", "j"),
              PageBreak(), J("ALLEGATO E - ATTO DI DESIGNAZIONE DEL RESPONSABILE DEL TRATTAMENTO (ART. 28 REG. UE 2016/679)", "tit")]
    for k, t in enumerate([
            f"{esc(ente_name(code))}, in qualità di titolare del trattamento, designa {esc(RAGIONE)} responsabile del "
            "trattamento dei dati personali connessi all'esecuzione del contratto, con particolare riferimento ai dati di "
            "tracciabilità dei dispositivi impiantati e ai dati identificativi del personale aziendale referente.",
            "Il responsabile tratta i dati esclusivamente per le finalità contrattuali e secondo le istruzioni documentate del "
            "titolare; garantisce che le persone autorizzate al trattamento si siano impegnate alla riservatezza; adotta le "
            "misure tecniche e organizzative di cui all'art. 32 del Regolamento, tra cui la cifratura dei dati in transito, il "
            "controllo degli accessi e la registrazione delle operazioni.",
            "Il responsabile non ricorre ad altri responsabili senza previa autorizzazione scritta del titolare; assiste il "
            "titolare nel garantire il rispetto degli obblighi di cui agli artt. da 32 a 36 del Regolamento e nel dare seguito "
            "alle richieste degli interessati.",
            "Il responsabile notifica al titolare, senza ingiustificato ritardo e comunque entro 24 ore dalla conoscenza, ogni "
            "violazione dei dati personali, fornendo le informazioni necessarie alla notifica all'autorità di controllo.",
            "Al termine del contratto il responsabile restituisce o cancella i dati, salvo che la conservazione sia richiesta dal "
            "diritto dell'Unione o nazionale, ivi compresi gli obblighi di conservazione dei dati di tracciabilità previsti "
            "dall'MDR, e mette a disposizione del titolare le informazioni necessarie a dimostrare il rispetto degli obblighi.",
            "Il titolare può effettuare verifiche e ispezioni, anche tramite terzi incaricati, con preavviso di almeno dieci "
            "giorni lavorativi."], 1):
        story.append(J(f"{k}. {t}", "j"))
    story.append(J(f"Per il titolare: {esc(DIRETTORE[code])} - Per il responsabile: {esc(ALESSANDRO['name'])}", "j"))
    return story, stip


# ------------------------------------------------------------------ G4 price revision
def revisione_richiesta_story():
    g = GARE["G4"]
    e = ente("P03")
    ct = CTR["CT-G4-L1-P03"]
    rows_ = [["Codice", "Descrizione", "Prezzo contrattuale €", "Prezzo richiesto dal 01/09/2026 €", "Variazione"]]
    for it in ct["articoli"].split("|"):
        p = CPRICE[(ct["id"], it)]
        rows_.append([it, ART[it]["descrizione"], price_it(p["prezzo_aggiudicato"]), price_it(p["prezzo_fatturato_da_01_09"]), "+3,00%"])
    S = SH
    return [Spacer(1, 2 * mm),
            J("Prot. n. 214/UG/2026", "j", S), J("Bologna, 18/06/2026", "j", S),
            J(f"Spett.le {esc(e['ragione_sociale'])}<br/>{esc(ENTE_SERV['P03'])}<br/>c.a. RUP {esc(g['rup'])}<br/>"
              f"PEC {esc(e['pec'])}", "j", S), Spacer(1, 3 * mm),
            J(f"<b>Oggetto: {esc(g['oggetto'])} - Lotto 1 - CIG {ct['cig']} - Contratto con decorrenza "
              f"{d_it(ct['decorrenza'])}. Istanza di revisione dei prezzi.</b>", "j", S),
            J("Con la presente la scrivente Società, aggiudicataria del lotto in oggetto, comunica di aver ricevuto dal "
              "fabbricante Haverford Surgical Ltd, tramite la propria società di distribuzione europea Haverford Surgical "
              "Europe Ltd, la comunicazione di aggiornamento del listino con un incremento del 3% sui prezzi delle "
              "suturatrici lineari e delle relative ricariche, con decorrenza 1° settembre 2026, motivato dall'aumento dei "
              "costi delle materie prime (titanio e polimeri tecnici) e dei costi energetici.", "j", S),
            J("Considerato l'andamento dei costi di approvvigionamento e di trasporto registrato nell'ultimo anno, si chiede "
              "l'adeguamento dei prezzi contrattuali dei seguenti codici nella misura del 3%, con decorrenza dal "
              "01/09/2026:", "j", S),
            grid(rows_, [27 * mm, 70 * mm, 25 * mm, 32 * mm, 18 * mm], right=(2, 3, 4), font=7.8, S=S),
            Spacer(1, 3 * mm),
            J("Si allega la comunicazione del fabbricante e si resta a disposizione per ogni ulteriore documentazione "
              "ritenuta utile all'istruttoria. Si chiede cortese riscontro entro il 31/07/2026.", "j", S),
            Spacer(1, 4 * mm),
            J(f"Distinti saluti.<br/><br/>{esc(RAGIONE)}<br/>{esc(LUCA['name'])} - Direttore commerciale<br/>"
              f"{esc(ALESSANDRO['name'])} - Amministratore Delegato<br/><i>(firmato digitalmente)</i>", "j", S),
            J("Allegato: lettera Haverford Surgical Europe Ltd del 04/06/2026", "j", S)]


def revisione_richiesta_bytes():
    return D.pdf_bytes(revisione_richiesta_story(), title="Istanza revisione prezzi - Lotto 1 CIG " + CTR["CT-G4-L1-P03"]["cig"],
                       author=CHIARA["name"], creator="Microsoft Word - Microsoft 365",
                       on_page=medivalle_letterhead("Ufficio Gare"), margins=(18, 18, 32, 22))


def revisione_rigetto_story():
    g = GARE["G4"]
    ct = CTR["CT-G4-L1-P03"]
    return [Spacer(1, 2 * mm),
            J("Prot. n. 0071482 del 22/09/2026", "j"), Spacer(1, 2 * mm),
            J(f"Spett.le {esc(RAGIONE)}<br/>{esc(SEDE_TXT)}<br/>PEC {esc(PEC_ADDR)}", "j"), Spacer(1, 3 * mm),
            J(f"<b>Oggetto: {esc(g['oggetto'])} - Lotto 1 - CIG {ct['cig']}. Riscontro all'istanza di revisione dei prezzi "
              f"del 18/06/2026 (Vs. prot. n. 214/UG/2026).</b>", "j"),
            J("In riferimento all'istanza in oggetto, con la quale codesta Società ha chiesto l'adeguamento del 3% dei prezzi "
              "unitari delle suturatrici lineari e delle relative ricariche a decorrere dal 01/09/2026, si comunica quanto "
              "segue.", "j"),
            J("Il contratto, stipulato a seguito di procedura bandita nel vigore del D.Lgs. 50/2016, prevede la revisione dei "
              "prezzi ai sensi dell'art. 29 del D.L. 4/2022 esclusivamente qualora la variazione dell'indice ISTAT dei prezzi "
              "alla produzione dei prodotti industriali, rilevata rispetto al momento dell'aggiudicazione, superi il 5%, e "
              "nella misura dell'80% della variazione eccedente tale soglia.", "j"),
            J("L'istruttoria condotta dall'Ufficio ha rilevato, per il periodo di riferimento (giugno 2025 - giugno 2026), una "
              "variazione dell'indice pertinente pari al +2,4%, inferiore alla soglia contrattuale. L'aumento di listino "
              "comunicato dal fabbricante non costituisce di per sé titolo per la modifica dei prezzi contrattuali.", "j"),
            J("<b>Per quanto sopra l'istanza non può essere accolta e restano invariati i prezzi di aggiudicazione di cui "
              "all'Allegato A del contratto.</b> Si invita pertanto codesta Società a fatturare le forniture ai prezzi "
              "contrattuali.", "j"),
            J("Avverso il presente provvedimento è possibile proporre ricorso nei termini di legge.", "j"),
            Spacer(1, 5 * mm),
            J(f"Il Responsabile Unico del Procedimento<br/>{esc(g['rup'])}<br/><i>(firmato digitalmente)</i>", "j")]


def revisione_rigetto_bytes():
    return D.pdf_bytes(revisione_rigetto_story(), title="Riscontro istanza revisione prezzi", author=ente_name("P03"),
                       creator="Sistema di protocollo informatico", on_page=ente_page("P03", "Prot. n. 0071482 del 22/09/2026"),
                       margins=(22, 20, 32, 22))


# ------------------------------------------------------------------ clarifications (open tenders)
QUESITI = {
    ("G7", 1): [("È possibile offrire kit procedurali con una composizione che differisce da quella indicata per elementi "
                 "non essenziali (ad es. numero di garze)?",
                 "Sì, purché siano presenti tutti i componenti indicati come essenziali nel capitolato tecnico; le differenze "
                 "devono essere evidenziate nella relazione tecnica e saranno oggetto di valutazione."),
                ("Per i camici rinforzati è ammessa l'offerta di una sola taglia?",
                 "No. Il lotto 4 richiede obbligatoriamente le taglie L e XL."),
                ("La certificazione CE dei teli in classe I sterile deve essere rilasciata da un organismo notificato?",
                 "Sì, per i dispositivi di classe I immessi sul mercato in condizione sterile è richiesto il certificato "
                 "dell'organismo notificato relativo agli aspetti di sterilità, unitamente alla dichiarazione di "
                 "conformità UE del fabbricante per ciascun codice offerto.")],
    ("G8", 1): [("Il dispositivo di sicurezza può essere di tipo attivo?",
                 "No. Il capitolato richiede dispositivi di sicurezza a funzionamento passivo."),
                ("Quante unità di campionatura vanno consegnate e dove?",
                 "Dieci pezzi per ciascun codice offerto, presso il Magazzino Sanitario Provinciale, Via Fratelli Cervi 66, "
                 "Reggio Emilia, entro il termine che sarà comunicato.")],
}


def chiarimenti_story(gid, n, version=2):
    g = GARE[gid]
    pub = dd(g["pubblicazione"])
    if n == 1:
        day = pub + dt.timedelta(days=16)
    else:
        day = dt.date(2026, 12, 2)
    story = [Spacer(1, 2 * mm), J(f"{esc(g['procedura'].split(',')[0].upper())}", "c"),
             J(f"<b>{esc(g['oggetto'])}</b>", "sub"), J(f"CHIARIMENTI N. {n}", "tit"),
             J(f"pubblicati in data {d_it(day)}", "sub")]
    if n == 1:
        for k, (q, a) in enumerate(QUESITI.get((gid, 1), []), 1):
            story += [J(f"<b>Quesito {k}</b>", "j"), J(esc(q), "j"), J(f"<b>Risposta</b>", "j"), J(esc(a), "j"), Spacer(1, 2 * mm)]
    else:
        orig = dd(g["scadenza_originale"]) if g["scadenza_originale"] else dd(g["scadenza_offerte"])
        new = dd(g["scadenza_offerte"])
        story += [J("<b>Quesito 3</b>", "j"),
                  J("Considerato il periodo festivo e i tempi necessari per l'approntamento della campionatura, si chiede se sia "
                    "possibile prorogare il termine di presentazione delle offerte.", "j"),
                  J("<b>Risposta</b>", "j")]
        if version == 1:
            story.append(J(f"Il termine di presentazione delle offerte resta fissato alle ore 12:00 del {d_it(orig)}. La "
                           f"campionatura dovrà pervenire entro il medesimo termine.", "j"))
        else:
            story += [J(f"Si comunica che, con provvedimento del RUP, il termine di presentazione delle offerte è prorogato alle "
                        f"<b>ore 12:00 del {d_it(new)}</b>. La prima seduta pubblica telematica è conseguentemente fissata "
                        f"al {d_it(new + dt.timedelta(days=1))} ore 10:00.", "j"),
                      J("La campionatura (10 pezzi per codice offerto) dovrà pervenire al Magazzino Sanitario Provinciale "
                        "entro le ore 12:00 dell'08/01/2027.", "j")]
        story += [J("<b>Quesito 4</b>", "j"),
                  J("Nella busta B è sufficiente allegare il certificato CE in corso di validità o è necessario allegare anche "
                    "eventuali certificati precedenti?", "j"),
                  J("<b>Risposta</b>", "j"),
                  J("È sufficiente il certificato in corso di validità alla data di presentazione dell'offerta. Qualora il "
                    "certificato scada nel corso del contratto, il fornitore dovrà trasmettere il certificato rinnovato.", "j")]
    story += [Spacer(1, 5 * mm), J(f"Il Responsabile Unico del Progetto<br/>{esc(g['rup'])}", "j")]
    return story


def chiarimenti_bytes(gid, n, version=2):
    g = GARE[gid]
    return D.pdf_bytes(chiarimenti_story(gid, n, version), title=f"Chiarimenti n. {n}", author=ente_name(g["ente"]),
                       creator="Microsoft Word - Microsoft 365", on_page=ente_page(g["ente"]), margins=(20, 20, 32, 22))


# ------------------------------------------------------------------ open tenders: DGUE draft, checklist, technical report draft
def dgue_blocks(gid):
    g = GARE[gid]
    lots = gara_lots(gid)
    return [("h1", "Documento di gara unico europeo (DGUE)"),
            ("meta", "Bozza compilata dall'Ufficio Gare - da importare nella piattaforma e firmare digitalmente"),
            ("h2", "Parte I: Informazioni sulla procedura di appalto e sull'amministrazione aggiudicatrice"),
            ("kv", [("Amministrazione aggiudicatrice", ente_name(g["ente"])), ("Titolo dell'appalto", g["oggetto"]),
                    ("Procedura", g["procedura"]), ("Lotti per i quali si partecipa", ", ".join(f"{lot_label(l)} (CIG {l['cig']})" for l in lots))]),
            ("h2", "Parte II: Informazioni sull'operatore economico"),
            ("kv", [("Denominazione", RAGIONE), ("Partita IVA", PIVA), ("Indirizzo postale", SEDE_TXT),
                    ("Persona di contatto", f"{CHIARA['name']} - {CHIARA['email']}"), ("Telefono", TEL), ("PEC", PEC_ADDR),
                    ("L'operatore economico è una microimpresa, piccola o media impresa?", "Sì (media impresa)"),
                    ("Partecipa in raggruppamento?", "No"),
                    ("Rappresentante", f"{ALESSANDRO['name']}, nato a Bologna il 14/03/1971, C.F. {CF_LR}, Amministratore Delegato"),
                    ("Affidamento sulle capacità di altri soggetti (avvalimento)", "No"),
                    ("Subappalto", "Sì, limitatamente al servizio di trasporto (Trasporti Sanitari Emiliani S.r.l.)")]),
            ("h2", "Parte III: Motivi di esclusione"),
            ("p", "A. Motivi legati a condanne penali: l'operatore dichiara che nei confronti dei soggetti di cui all'art. 94 "
                  "del D.Lgs. 36/2023 non è stata pronunciata condanna con sentenza definitiva per i reati ivi indicati."),
            ("p", "B. Pagamento di imposte o contributi previdenziali: l'operatore ha soddisfatto tutti gli obblighi. DURC in "
                  "corso di validità."),
            ("p", "C. Insolvenza, conflitto di interessi o illeciti professionali: nessuna delle situazioni indicate."),
            ("h2", "Parte IV: Criteri di selezione"),
            ("kv", [("Iscrizione registro imprese", f"CCIAA di Bologna, REA {REA}"),
                    ("Certificazione qualità", "UNI EN ISO 9001:2015 e UNI EN ISO 13485:2016 - CertiMed Europa S.r.l. - scad. 17/04/2027"),
                    ("Fatturato specifico ultimo triennio", "[da completare con i dati di bilancio 2023-2025 - chiedere a G. Romano]")]),
            ("h2", "Parte VI: Dichiarazioni finali"),
            ("p", "Il sottoscritto dichiara formalmente che le informazioni riportate nelle parti da II a V sono veritiere e "
                  "corrette e di essere consapevole delle conseguenze di una grave falsa dichiarazione."),
            ("p", "Luogo e data: Bologna, ____/____/______          Firma digitale del legale rappresentante: ____________")]


def checklist_sheet(gid):
    g = GARE[gid]
    rows_ = [[f"CHECKLIST DOCUMENTAZIONE - {g['oggetto'][:80]}"], [f"Ente: {ente_name(g['ente'])} - RUP {g['rup']}"],
             [f"Scadenza offerte: {d_it(g['scadenza_originale'] or g['scadenza_offerte'])} ore 12:00"], [],
             ["N.", "Documento", "Busta", "Obbligatorio", "Stato", "Chi", "Note"]]
    busta = lambda d: "C" if "economica" in d.lower() else ("B" if any(x in d.lower() for x in ("tecnic", "schede", "certificat", "conformit", "campion")) else "A")
    stato = {"pronto": "OK", "mancante": "MANCA", "in_preparazione": "in corso", "non_richiesta": "n.a."}
    who = {"A": "Beatrice", "B": "Chiara / Elena (qualità)", "C": "Chiara / Luca"}
    for d in [x for x in GDOC if x["gara"] == gid]:
        b = busta(d["documento"])
        rows_.append([int(d["n"]), d["documento"], b, "sì" if d["obbligatorio"] == "true" else "no", stato[d["stato"]], who[b], d["nota"]])
    return [{"name": "Checklist", "rows": rows_, "bold_rows": [0, 4], "freeze": "A6", "widths": {"B": 52, "G": 70}}]


def relazione_blocks(gid):
    g = GARE[gid]
    lots = gara_lots(gid)
    b = [("h1", f"Offerta tecnica - Relazione tecnica"), ("meta", f"{g['oggetto']} - BOZZA in lavorazione (non inviare)"),
         ("h2", "1. Presentazione dell'operatore economico"),
         ("p", f"{RAGIONE} opera dal 1996 nella distribuzione di dispositivi medici alle aziende sanitarie dell'Emilia-Romagna. "
               "Dispone di un magazzino a temperatura controllata di 2.400 m² a Granarolo dell'Emilia, gestito con sistema "
               "informativo che assicura la tracciabilità per lotto e scadenza di ogni unità consegnata, e di un sistema "
               "qualità certificato ISO 9001 e ISO 13485.")]
    for l in lots:
        b += [("h2", f"{lot_label(l)} - {l['descrizione']} (CIG {l['cig']})"),
              ("table", ["Codice", "REF", "Descrizione", "Classe", "Rep. n.", "UDI-DI"],
               [[it, ART[it]["ref"], ART[it]["descrizione"], ART[it]["classe"], ART[it]["repertorio"], ART[it]["udi_di"]]
                for it in l["articoli"].split("|")]),
              ("p", "Caratteristiche migliorative: [TODO Chiara - riprendere i punti di forza dalle schede del fabbricante]"),
              ("p", "Prova in uso e formazione: affiancamento in sala operatoria da parte del product specialist del "
                    "fabbricante nelle prime due settimane di fornitura.")]
    b += [("h2", "Servizi connessi"),
          ("bullets", ["Consegna entro 3 giorni lavorativi (24 ore per le urgenze) con mezzi dedicati",
                       "Referente vigilanza: Elena Marino (PRRC), comunicazione FSN/FSCA via PEC entro 24 ore",
                       "Reportistica trimestrale dei consumi per centro di costo", "Gestione resi e sostituzioni senza oneri"])]
    return b


# ------------------------------------------------------------------ folders and run
FOLDER_SUBJ = {"G1": "CVC PICC periferici", "G2": "mezzi osteosintesi", "G3": "medicazioni avanzate",
               "G4": "suturatrici", "G5": "circuiti anestesia", "G6": "siringhe aghi (aggregata TdP-VdE)",
               "G7": "teli e camici", "G8": "cateteri periferici sicurezza"}
NICK = {"P01": "AUSL Valle del Reno", "P02": "Felsineo", "P03": "AUSL Pianura Estense", "P04": "AUSL Terre del Panaro",
        "P05": "Aldrovandi", "P06": "AUSL Romagna Costiera", "P07": "AO Santa Viviana", "P08": "AUSL Val d'Enza"}
SHORT = {"P01": "AVR", "P02": "PFE", "P03": "APE", "P04": "ATP", "P05": "IOVA", "P06": "ARC", "P07": "ASV", "P08": "AUSL VdE"}


def folder(gid):
    g = GARE[gid]
    return out(SRV, *BASE, D.fname(f"{g['pubblicazione'][:4]} - {NICK[g['ente']]} - {FOLDER_SUBJ[gid]}"))


def _names(gid):
    """Each tender saved its files a bit differently."""
    r = R("names", gid)
    style = r.randint(0, 2)
    sh = SHORT[GARE[gid]["ente"]]
    if style == 0:
        return {"disc": "Disciplinare di gara.pdf", "cap": "Capitolato tecnico.pdf", "agg": f"Determina aggiudicazione {sh}.pdf",
                "off": "Offerta economica {lot}.pdf", "ctr": "Contratto {code} firmato.pdf"}
    if style == 1:
        return {"disc": f"DISCIPLINARE_{sh}_def.pdf", "cap": f"CAPITOLATO_TECNICO_{sh}.pdf",
                "agg": f"aggiudicazione definitiva {GARE[gid]['aggiudicazione'][:4]}.pdf",
                "off": "OFF_ECONOMICA_{lot}_firmata.pdf", "ctr": "contratto rep {rep} {code}.pdf"}
    return {"disc": f"01 Disciplinare {sh}.pdf", "cap": "02 Capitolato tecnico e fabbisogni.pdf",
            "agg": f"Delibera aggiudicazione {sh}.pdf", "off": "Offerta economica {lot} - DEF.pdf",
            "ctr": "Contratto fornitura {code} (scansione).pdf"}


def run():
    n = 0
    gids = sorted(GARE)
    if sample():
        gids = ["G4", "G8"]  # one awarded tender (with the price revision) and one open tender
    for gid in gids:
        g = GARE[gid]
        f = folder(gid)
        nm = _names(gid)
        code = g["ente"]
        pub = dd(g["pubblicazione"])
        lots = gara_lots(gid)
        cig_all = "|".join(l["cig"] for l in lots)
        # disciplinare + capitolato
        p = os.path.join(f, nm["disc"])
        _build(p, disciplinare_story(gid), code, "Disciplinare di gara", pub)
        REG.add("gare", p, tipo="disciplinare", gara=gid, cig=cig_all, data=g["pubblicazione"], firmato=False, scansionato=False)
        p = os.path.join(f, nm["cap"])
        _build(p, capitolato_story(gid), code, "Capitolato tecnico", pub)
        REG.add("gare", p, tipo="capitolato", gara=gid, cig=cig_all, data=g["pubblicazione"], firmato=False, scansionato=False)
        n += 2
        if g["stato"] == "aggiudicata":
            for l in gara_lots(gid, awarded_only=True):
                lot = lot_label(l)
                pdf = offer_pdf(gid, l)
                p = os.path.join(f, "Offerta", nm["off"].format(lot=lot))
                D.write_bytes(p, pdf)
                REG.add("gare", p, tipo="offerta_economica", gara=gid, cig=l["cig"], data=g["scadenza_offerte"], firmato=False, scansionato=False)
                p7 = os.path.join(f, "Offerta", D.fname(f"Offerta economica {lot}.pdf") + ".p7m")
                D.write_bytes(p7, cms_sign(pdf, "firma_medivalle"))
                REG.add("gare", p7, tipo="offerta_economica_firmata", gara=gid, cig=l["cig"], data=g["scadenza_offerte"], firmato=True, scansionato=False)
                n += 2
            p = os.path.join(f, nm["agg"])
            D.write_bytes(p, aggiudicazione_bytes(gid))
            REG.add("gare", p, tipo="aggiudicazione", gara=gid, cig=cig_all, data=g["aggiudicazione"], firmato=True, scansionato=False)
            n += 1
            for k, ec in enumerate(g["enti"].split("|")):
                scan = R("scan", gid, ec).random() < 0.4
                story, stip = contract_story(gid, ec, signed_scan=scan)
                rep = R("rep", gid, ec).randint(800, 2400)
                name = nm["ctr"].format(code=SHORT[ec], rep=rep)
                p = os.path.join(f, "Contratto", name)
                _build(p, story, ec, "Contratto di fornitura", stip, scan=scan, seed=f"ctr{gid}{ec}")
                cigs = "|".join(c["cig"] for c in CTR.values() if c["gara"] == gid and c["cliente"] == ec)
                REG.add("gare", p, tipo="contratto", gara=gid, cig=cigs, data=stip.isoformat(), firmato=True, scansionato=scan, ente=ec)
                n += 1
            if gid == "G4":
                cig1 = CTR["CT-G4-L1-P03"]["cig"]
                p = os.path.join(f, "Revisione prezzi 2026", "Istanza revisione prezzi lotto 1 - 18-06-2026.pdf")
                D.write_bytes(p, revisione_richiesta_bytes())
                REG.add("gare", p, tipo="istanza_revisione_prezzi", gara=gid, cig=cig1, data="2026-06-18", firmato=True, scansionato=False)
                p = os.path.join(f, "Revisione prezzi 2026", "risposta AUSL PE prot 71482.pdf")
                D.write_bytes(p, revisione_rigetto_bytes())
                REG.add("gare", p, tipo="rigetto_revisione_prezzi", gara=gid, cig=cig1, data="2026-09-22", firmato=True, scansionato=False)
                n += 2
        else:
            p = os.path.join(f, "Chiarimenti n. 1.pdf")
            D.write_bytes(p, chiarimenti_bytes(gid, 1))
            REG.add("gare", p, tipo="chiarimenti", gara=gid, cig=cig_all, data=(pub + dt.timedelta(days=16)).isoformat(),
                    firmato=False, scansionato=False, versione=1)
            n += 1
            if gid == "G8":
                p = os.path.join(f, "chiarimenti 2 AUSL VdE.pdf")
                D.write_bytes(p, chiarimenti_bytes(gid, 2, version=1))
                REG.add("gare", p, tipo="chiarimenti", gara=gid, cig=cig_all, data="2026-12-02", firmato=False, scansionato=False,
                        versione="2 (prima versione, scadenza 22/12/2026)")
                n += 1
            when = dt.datetime(2026, 12, 4, 17, 40) if gid == "G8" else dt.datetime(2026, 12, 3, 18, 5)
            p = os.path.join(f, D.fname(f"DGUE {SHORT[code]} bozza.docx"))
            D.docx(p, dgue_blocks(gid), title="DGUE", author=CHIARA["name"], when=when)
            REG.add("gare", p, tipo="dgue_bozza", gara=gid, cig=cig_all, data=when.date().isoformat(), firmato=False, scansionato=False)
            p = os.path.join(f, D.fname(f"Checklist documentazione {SHORT[code]}.xlsx"))
            D.xlsx(p, checklist_sheet(gid), creator=CHIARA["name"], when=when)
            REG.add("gare", p, tipo="checklist", gara=gid, cig=cig_all, data=when.date().isoformat(), firmato=False, scansionato=False)
            p = os.path.join(f, "Offerta tecnica - relazione (bozza).docx")
            D.docx(p, relazione_blocks(gid), title="Relazione tecnica", author=CHIARA["name"], when=when)
            REG.add("gare", p, tipo="relazione_tecnica_bozza", gara=gid, cig=cig_all, data=when.date().isoformat(), firmato=False, scansionato=False)
            n += 3
    return n
