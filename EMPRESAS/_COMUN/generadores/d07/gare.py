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


def capitolato_story(gid):
    g = GARE[gid]
    code = g["ente"]
    lots = gara_lots(gid)
    story = [Spacer(1, 4 * mm), J("CAPITOLATO TECNICO", "tit"), J(f"<b>{esc(g['oggetto'])}</b>", "sub")]
    n = 0

    def A(title, paras):
        nonlocal n
        n += 1
        article(story, n, title, paras)

    A("Oggetto", ["Il presente capitolato definisce le caratteristiche tecniche minime, a pena di esclusione, dei dispositivi "
                  "oggetto di fornitura, i fabbisogni presunti per l'intera durata contrattuale e le modalità di esecuzione.",
                  "Le caratteristiche indicate come minime devono essere possedute da tutti i dispositivi offerti; il possesso "
                  "di caratteristiche migliorative è valutato secondo i criteri del disciplinare."])
    for l in lots:
        items = l["articoli"].split("|")
        fams = []
        for it in items:
            if family(it) not in fams:
                fams.append(family(it))
        paras = [f"CIG {l['cig']} - importo a base d'asta {eur(l['base_asta'])} IVA esclusa. Caratteristiche minime:"]
        for f in fams:
            for s in SPECS.get(f, []):
                paras.append(("li", "- " + esc(s)))
        A(f"{lot_label(l)} - {l['descrizione']}", paras)
        qs = lot_quantities(l)
        rows_ = [["Voce", "Descrizione del fabbisogno", "U.M.", "Fabbisogno presunto", "Prezzo unitario a base d'asta"]]
        for k, (it, q, p) in enumerate(qs, 1):
            desc = ART[it]["descrizione"].replace(", sterile", "")
            rows_.append([f"{l['lotto']}.{k}", desc, "pz" if ART[it]["um"] == "PZ" else "conf.", qty_it(q),
                          price_it(base_unit(l, it))])
        story.append(grid(rows_, [12 * mm, 92 * mm, 12 * mm, 26 * mm, 30 * mm], right=(3, 4), font=8))
        story.append(Spacer(1, 2 * mm))
    A("Normativa di riferimento", ["I dispositivi devono essere conformi al Regolamento (UE) 2017/745 e ai relativi atti "
                                   "di esecuzione, al D.Lgs. 137/2022, alle norme tecniche armonizzate applicabili e alle "
                                   "disposizioni nazionali sul Repertorio dei dispositivi medici e sulla codifica CND.",
                                   "Per i dispositivi legittimamente immessi sul mercato ai sensi della Direttiva 93/42/CEE il "
                                   "concorrente documenta la sussistenza delle condizioni previste dall'art. 120 del Reg. (UE) "
                                   "2017/745, come modificato dal Reg. (UE) 2023/607, mediante dichiarazione del fabbricante e "
                                   "lettera di conferma dell'organismo notificato.",
                                   "La documentazione tecnica deve essere resa disponibile in lingua italiana; le schede "
                                   "tecniche devono riportare per ciascun codice la classe di rischio, il numero di repertorio, "
                                   "l'UDI-DI, il metodo di sterilizzazione e la validità totale del prodotto."])
    A("Campionatura", ["Ai fini della verifica di conformità e della prova in uso, i concorrenti consegnano, entro il termine "
                       "indicato dalla stazione appaltante, campionatura gratuita pari a 10 pezzi per ciascun codice offerto, "
                       "presso il magazzino indicato, con bolla recante la dicitura «Campionatura gara» e il riferimento al "
                       "lotto. La campionatura non viene restituita."])
    A("Confezionamento ed etichettatura", ["Ogni confezione deve riportare in lingua italiana le informazioni di cui "
                                           "all'allegato I, capo III del Reg. (UE) 2017/745: denominazione, codice, lotto, "
                                           "data di scadenza, metodo di sterilizzazione, UDI, nome del fabbricante e del "
                                           "mandatario, ove presente.",
                                           "Le istruzioni per l'uso sono fornite in lingua italiana, anche in formato "
                                           "elettronico ove consentito dal Reg. (UE) 2021/2226."])
    A("Servizi connessi", ["Il fornitore garantisce un referente commerciale e un referente per la vigilanza, la formazione "
                           "del personale sanitario all'avvio della fornitura e ad ogni variazione di prodotto, e la "
                           "reportistica trimestrale dei consumi per unità operativa.",
                           "Eventuali variazioni di prodotto (cambio di codice, di fabbricante o di confezionamento) in corso "
                           "di contratto devono essere preventivamente autorizzate dall'Azienda."])
    story += [Spacer(1, 5 * mm), J(f"Il Responsabile Unico del Progetto<br/>{esc(g['rup'])}", "j")]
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

    A("Premesse e documenti contrattuali", ["Le premesse costituiscono parte integrante del presente contratto. Fanno "
                                            "parte del contratto, anche se non materialmente allegati, il disciplinare di gara, "
                                            "il capitolato tecnico, l'offerta tecnica e l'offerta economica del Fornitore."])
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
        f"Il mancato utilizzo del bonifico bancario o postale costituisce causa di risoluzione del contratto."])
    A("Garanzia definitiva", [f"A garanzia degli obblighi assunti il Fornitore ha costituito garanzia definitiva mediante "
                              f"polizza fideiussoria n. {R('pol', gid, code).randint(100000, 999999)}/{stip.year} per un importo "
                              f"di {eur(m2(tot * Decimal('0.05')))}, ridotto ai sensi di legge per il possesso della "
                              f"certificazione di qualità."])
    A("Vigilanza, certificazioni e avvisi di sicurezza", [
        "Il Fornitore garantisce la validità delle certificazioni CE/UE dei dispositivi per l'intera durata contrattuale e "
        "comunica senza ritardo ogni variazione, sospensione o scadenza delle stesse.",
        "Gli avvisi di sicurezza e i richiami sono comunicati via PEC alla Farmacia entro 24 ore dalla ricezione, con "
        "l'elenco dei lotti e delle quantità consegnate all'Azienda."])
    A("Penali, risoluzione e recesso", [f"Si applicano le penali previste dal disciplinare di gara. L'Azienda può risolvere il "
                                        f"contratto e recedere nei casi previsti dagli artt. {'108 e 109' if old else '122 e 123'} "
                                        f"del {lx}."])
    A("Subappalto e cessione", ["È vietata la cessione del contratto. Il subappalto è ammesso nei limiti dichiarati in sede "
                                "di offerta per i soli servizi di trasporto."])
    A("Spese, registrazione e foro", [f"Il presente contratto è soggetto a registrazione solo in caso d'uso. L'imposta di "
                                      f"bollo è a carico del Fornitore. Per ogni controversia è competente il Foro di "
                                      f"{FORO.get(e['provincia'], 'Bologna')}."])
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
