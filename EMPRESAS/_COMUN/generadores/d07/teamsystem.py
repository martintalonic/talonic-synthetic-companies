"""TeamSystem exports (Excel, as produced by 'Esporta in Excel' from each list view).

Anagrafica clienti, Anagrafica fornitori, Anagrafica articoli e lotti, Movimenti di magazzino, Ordini clienti,
Scadenzario clienti and Scadenzario fornitori. Customers and suppliers appear with their TeamSystem code and the
name typed at data entry (capitals, abbreviations); items with the Medivalle code."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from .base import (D, TS, out, REG, CLI, SUP, ART, LOT, ORD, OLINES, MOV, INV, INV_BY, OPENING, INC, APPL, PINV, PAG,
                   DDT, dd, dec, m2, TODAY, END, sample)

WHEN = dt.datetime(2026, 12, 7, 8, 42)
CREATOR = "TeamSystem"
MAG = "MAG01 - Granarolo dell'Emilia"


def _name(code):
    if code in CLI:
        return CLI[code]["nome_teamsystem"]
    if code in SUP:
        return SUP[code]["ragione_sociale"].upper()
    return code


def _ts(code):
    return CLI[code]["ts_code"] if code in CLI else SUP[code]["ts_code"]


def clienti():
    hdr = ["Codice", "Ragione sociale", "Partita IVA", "Codice fiscale", "Indirizzo", "CAP", "Località", "Prov.", "Nazione",
           "E-mail", "PEC", "Cod. destinatario SDI", "Cod. ufficio IPA", "Split payment", "Cod. pag.", "Descrizione pagamento",
           "Banca d'appoggio", "Agente", "Zona", "Listino", "Sconto %", "Categoria"]
    pay_code = {"Ri.Ba. 60 gg d.f.f.m.": "RB60FM", "Bonifico 60 gg d.f.f.m.": "BB60FM", "Bonifico 90 gg d.f.f.m.": "BB90FM",
                "Bonifico 60 gg d.r.f.": "BB60DF"}
    rows = [hdr]
    for c in sorted(CLI.values(), key=lambda c: c["ts_code"]):
        rows.append([c["ts_code"], c["nome_teamsystem"], c["partita_iva"], c["codice_fiscale"], c["indirizzo"].upper(), c["cap"],
                     c["comune"].upper(), c["provincia"], "IT", c["email"], c["pec"], c["codice_destinatario"] if c["tipo"] == "privato" else "",
                     c["codice_ipa"], "S" if c["split_payment"] == "true" else "N", pay_code[c["pagamento"]], c["pagamento"],
                     c["banca_appoggio"], {"mv04": "001 RICCI LUCA", "mv05": "002 ESPOSITO MARCO"}[c["agente"]],
                     "EMILIA-ROMAGNA", "PA-GARA" if c["tipo"] == "pubblico" else "LIST2026",
                     Decimal(c["sconto_listino_pct"]) if c["sconto_listino_pct"] else None,
                     "ENTE PUBBLICO" if c["tipo"] == "pubblico" else c["struttura_it"].upper()])
    return [{"name": "Clienti", "rows": rows, "autofilter": True, "formats": {20: "0"}}]


def fornitori():
    hdr = ["Codice", "Ragione sociale", "Partita IVA", "Indirizzo", "CAP", "Località", "Nazione", "IBAN", "Cod. pag.",
           "Giorni", "Categoria", "Modalità ricezione fatture"]
    rows = [hdr]
    chan = {"sdi_p7m": "SDI (firmata)", "sdi_xml": "SDI", "pdf_ue": "PDF via e-mail + integrazione TD18"}
    for s in sorted(SUP.values(), key=lambda s: s["ts_code"]):
        rows.append([s["ts_code"], s["ragione_sociale"].upper(), s["partita_iva"], s["indirizzo"], s["cap"], s["citta"],
                     s["paese"], s["iban"], "BB%sFM" % s["giorni_pagamento"] if s["giorni_pagamento"] != "0" else "RIMDIR",
                     int(s["giorni_pagamento"]), "FABBRICANTE DM" if s["tipo"] == "fabbricante" else "SERVIZI",
                     chan[s["fatturazione"]]])
    return [{"name": "Fornitori", "rows": rows, "autofilter": True}]


def articoli_lotti():
    hdr = ["Codice articolo", "Descrizione", "UM", "Fornitore abituale", "Cod. art. fornitore", "Classe DM", "CND",
           "N. repertorio", "UDI-DI (GTIN)", "Aliq. IVA", "Pz/conf.", "Prezzo listino 2026", "Gest. lotti", "Gest. scadenze",
           "Famiglia"]
    rows = [hdr]
    for a in sorted(ART.values(), key=lambda a: a["code"]):
        rows.append([a["code"], a["descrizione"].upper()[:80], a["um"], _ts(a["fabbricante"]), a["ref"], a["classe"], a["cnd"],
                     a["repertorio"], a["udi_di"], int(a["aliquota_iva"]), int(a["confezione"]), dec(a["prezzo_listino"]), "S", "S",
                     a["famiglia"].upper()])
    hdr2 = ["Codice articolo", "Descrizione", "Lotto", "Data produzione", "Data scadenza", "Data primo carico",
            "Q.tà caricata", "Q.tà scaricata", "Q.tà resa", "Giacenza", "Stato lotto"]
    returned = defaultdict(int)
    for m in MOV:
        if m["causale"] == "RES":
            returned[m["lotto"]] += int(m["qta"])
    out_ = defaultdict(int)
    for m in MOV:
        if m["causale"] in ("SCA", "RFO"):
            out_[m["lotto"]] += int(m["qta"])
    rows2 = [hdr2]
    for l in sorted(LOT.values(), key=lambda l: (l["articolo"], l["data_carico"], l["lotto"])):
        st = {"Richiamato": "RICHIAMATO", "Bloccato FSCA": "BLOCCATO"}.get(l["stato"], "ATTIVO" if int(l["giacenza_30_11"]) else "ESAURITO")
        rows2.append([l["articolo"], ART[l["articolo"]]["descrizione"].upper()[:60], l["lotto"], dd(l["data_produzione"]),
                      dd(l["scadenza"]), dd(l["data_carico"]), int(l["qta_caricata"]), out_[l["lotto"]] if l["lotto"] in out_ else 0,
                      returned.get(l["lotto"], 0), int(l["giacenza_30_11"]), st])
    return [{"name": "Articoli", "rows": rows, "autofilter": True, "formats": {11: "#,##0.0000"}},
            {"name": "Lotti", "rows": rows2, "autofilter": True, "formats": {6: "#,##0", 7: "#,##0", 8: "#,##0", 9: "#,##0"}}]


def movimenti():
    hdr = ["Data reg.", "Causale", "Descrizione causale", "N. documento", "Cod. cli/for", "Ragione sociale", "Codice articolo",
           "Descrizione articolo", "Lotto", "Scadenza lotto", "Q.tà carico", "Q.tà scarico", "UM", "Magazzino"]
    rows = [hdr]
    for m in MOV:
        car = int(m["qta"]) if m["segno"] == "1" else None
        sca = int(m["qta"]) if m["segno"] == "-1" else None
        rows.append([dd(m["data"]), m["causale"], m["descrizione_causale"].upper(), m["documento"], _ts(m["soggetto"]),
                     _name(m["soggetto"]), m["articolo"], ART[m["articolo"]]["descrizione"].upper()[:60], m["lotto"],
                     dd(m["scadenza"]), car, sca, ART[m["articolo"]]["um"], MAG])
    return [{"name": "Movimenti", "rows": rows, "autofilter": True, "formats": {10: "#,##0", 11: "#,##0"}}]


def ordini():
    hdr = ["N. ordine", "Data ordine", "Cod. cliente", "Cliente", "Canale", "Rif. ordine cliente / ID NSO", "CIG", "Riga",
           "Codice articolo", "Descrizione", "Q.tà ordinata", "Q.tà evasa", "Prezzo unit.", "Importo riga", "Stato riga"]
    ch = {"NSO": "NSO", "email": "E-MAIL", "telefono": "TELEFONO", "agente": "AGENTE"}
    rows = [hdr]
    for o in sorted(ORD.values(), key=lambda o: o["id"]):
        for l in OLINES[o["id"]]:
            q, qe = int(l["qta"]), int(l["qta_evasa"])
            rows.append([o["id"], dd(o["data"]), _ts(o["cliente"]), _name(o["cliente"]), ch[o["canale"]], o["rif_cliente"],
                         o["cig"], int(l["riga"]), l["articolo"], ART[l["articolo"]]["descrizione"].upper()[:60], q, qe,
                         dec(l["prezzo"]), m2(q * dec(l["prezzo"])), "EVASA" if qe >= q else ("PARZIALE" if qe else "APERTA")])
    return [{"name": "Righe ordini", "rows": rows, "autofilter": True, "formats": {10: "#,##0", 11: "#,##0", 12: "#,##0.0000"}}]


def scadenzario_clienti():
    paid = defaultdict(lambda: Decimal("0"))
    last = {}
    ins = {}
    incby = {i["id"]: i for i in INC}
    for a in APPL:
        inc = incby[a["incasso"]]
        if inc["esito"] == "pagato":
            paid[a["fattura"]] += dec(a["importo"])
            last[a["fattura"]] = max(last.get(a["fattura"], ""), inc["data"])
        else:
            ins[a["fattura"]] = inc
    hdr = ["Cod. cliente", "Cliente", "N. documento", "Data doc.", "Tipo doc.", "Scadenza", "Tipo pag.", "Importo scadenza",
           "Incassato", "Residuo", "Data incasso", "Stato", "Gg. ritardo al 30/11", "Note"]
    rows = [hdr]
    items = []
    for o in OPENING:
        items.append((o["cliente"], o["id"], o["numero"], o["data"], "FT", o["scadenza"], o["pagamento"], dec(o["da_incassare"])))
    for i in INV:
        if i["stato_sdi"] == "scartata" or i["esito"] == "rifiutata":
            continue
        tipo = {"TD01": "FT", "TD24": "FD", "TD04": "NC"}[i["tipo_documento"]]
        amt = dec(i["da_incassare"]) * (-1 if tipo == "NC" else 1)
        items.append((i["cliente"], i["id"], i["numero"], i["data"], tipo, i["scadenza"] or i["data"], i["pagamento"], amt))
    for (cu, iid, num, d, tipo, sc, pag, amt) in sorted(items, key=lambda x: (CLI[x[0]]["ts_code"], x[3], x[2])):
        p = paid.get(iid, Decimal("0"))
        res = m2(amt - p)
        if tipo == "NC":
            res = amt
        stato = "CHIUSA" if res == 0 else ("INSOLUTA" if iid in ins else "APERTA")
        late = max(0, (END - dd(sc)).days) if res > 0 else 0
        note = ""
        if iid in ins:
            note = "RIBA INSOLUTA - " + ins[iid]["nota"].upper()
        if CLI[cu]["split_payment"] == "true" and tipo != "NC":
            note = (note + " " if note else "") + "SPLIT PAYMENT: IMPORTO AL NETTO IVA"
        rows.append([CLI[cu]["ts_code"], CLI[cu]["nome_teamsystem"], num, dd(d), tipo, dd(sc), pag, amt, p, res,
                     dd(last[iid]) if iid in last else None, stato, late or None, note])
    return [{"name": "Scadenzario clienti", "rows": rows, "autofilter": True}]


def scadenzario_fornitori():
    paid = {p["fattura"]: p for p in PAG}
    hdr = ["Cod. fornitore", "Fornitore", "N. documento", "Data doc.", "Data ricezione", "Scadenza", "Importo", "Pagato",
           "Residuo", "Data pagamento", "Stato", "Blocco pagamento"]
    rows = [hdr]
    for p in sorted(PINV, key=lambda p: (SUP[p["fornitore"]]["ts_code"], p["data"], p["numero"])):
        pg = paid.get(p["id"])
        tot = dec(p["totale"])
        stato = "PAGATA" if pg else "APERTA"
        block = "SI - IN VERIFICA" if p["nota"] in ("qty_mismatch", "price_mismatch", "not_received") else ""
        rows.append([SUP[p["fornitore"]]["ts_code"], SUP[p["fornitore"]]["ragione_sociale"].upper(), p["numero"], dd(p["data"]),
                     dd(p["data_ricezione"]), dd(p["scadenza"]), tot, tot if pg else Decimal("0"), Decimal("0") if pg else tot,
                     dd(pg["data"]) if pg else None, stato, block])
    return [{"name": "Scadenzario fornitori", "rows": rows, "autofilter": True}]


FILES = [("Anagrafica clienti.xlsx", clienti, "anagrafica_clienti"),
         ("Anagrafica fornitori.xlsx", fornitori, "anagrafica_fornitori"),
         ("Anagrafica articoli e lotti.xlsx", articoli_lotti, "articoli_lotti"),
         ("Movimenti di magazzino 01-06-2026_30-11-2026.xlsx", movimenti, "movimenti"),
         ("Ordini clienti giu-nov 2026.xlsx", ordini, "ordini"),
         ("Scadenzario clienti al 30-11-2026.xlsx", scadenzario_clienti, "scadenzario_clienti"),
         ("Scadenzario fornitori al 30-11-2026.xlsx", scadenzario_fornitori, "scadenzario_fornitori")]


def run():
    n = 0
    for fn, f, kind in FILES:
        sheets = f()
        if sample():
            for s in sheets:
                s["rows"] = s["rows"][:60]
        p = out(TS, fn)
        D.xlsx(p, sheets, creator=CREATOR, when=WHEN)
        REG.add("teamsystem", p, tipo=kind, righe=sum(len(s["rows"]) - 1 for s in sheets))
        n += 1
    return n
