"""FatturaPA / SdI: issued and received e-invoices as the TeamSystem e-invoicing hub stores them.

- Fatture attive/<aaaa-mm>/: IT04182730376_<progressivo>.xml (FPA12 to public bodies, FPR12 to private customers, TD04
  credit notes, TD24 deferred invoices) with every SdI notification: _RC_, _NS_, _MC_, _NE_, _DT_.
- Fatture passive/<aaaa-mm>/: suppliers' invoices received through the SdI (.xml or signed .xml.p7m) with the SdI
  metadata file (_MT_001.xml) and, for some suppliers, a courtesy PDF.
- Fatture passive/Fornitori UE (PDF)/: invoices of the EU manufacturers, PDF by email (German or English).
- Autofatture TD18/<aaaa-mm>/: the TD18 integration documents Medivalle sends for those purchases, with their RC.
Structure follows FatturaPA v1.2.2 and the SdI message schema v1.0; signatures use fictional certificates (d07/pki)."""
import base64
from comun import fmt_iban
import datetime as dt
import hashlib
import os
import subprocess
import tempfile
from decimal import Decimal

from lxml import etree

from .i18n import FOREIGN_DESC

from .base import (D, SDI, out, REG, EMP, PIVA, RAGIONE, SEDE, CLI, SUP, ART, INV, INV_BY, ILINES, SDIN, DDT, ORD, CTR,
                   PINV, PINV_BY, PILINES, CAR, CARL, BANK1, BANK2, MAILBOX, dd, dec, m2, d_it, d_de, d_en, mese, R, PKI,
                   cms_sign, pick, sample, LOT, TEL)

NS_P = "http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2"
NS_DS = "http://www.w3.org/2000/09/xmldsig#"
NS_XSI = "http://www.w3.org/2001/XMLSchema-instance"
NS_MSG = "http://ivaservizi.agenziaentrate.gov.it/docs/xsd/messaggi/v1.0"
SCHEMA_LOC = "http://ivaservizi.agenziaentrate.gov.it/docs/xsd/fatture/v1.2 http://www.fatturapa.gov.it/export/fatturazione/sdi/fatturapa/v1.2/Schema_del_file_xml_FatturaPA_versione_1.2.xsd"
RECV_CODE = EMP["codice_destinatario_ricezione"]


def f2(x):
    return f"{Decimal(str(x)).quantize(Decimal('0.01'))}"


def fp(x):
    """PrezzoUnitario: 2 to 8 decimals; keep the 4 decimals of cheap items."""
    x = Decimal(str(x))
    return f"{x.quantize(Decimal('0.0001'))}" if x < 1 else f"{x.quantize(Decimal('0.01'))}"


def sub(parent, tag, text=None, **attrs):
    e = etree.SubElement(parent, tag, **attrs)
    if text is not None:
        e.text = str(text)
    return e


def xml_bytes(root):
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


def _chunks(s, n=200):
    return [s[i:i + n] for i in range(0, len(s), n)] if s else []


# ------------------------------------------------------------------ parties
def _cedente_medivalle(parent):
    cp = sub(parent, "CedentePrestatore")
    da = sub(cp, "DatiAnagrafici")
    idf = sub(da, "IdFiscaleIVA")
    sub(idf, "IdPaese", "IT")
    sub(idf, "IdCodice", PIVA)
    sub(da, "CodiceFiscale", PIVA)
    sub(sub(da, "Anagrafica"), "Denominazione", RAGIONE)
    sub(da, "RegimeFiscale", "RF01")
    s = sub(cp, "Sede")
    sub(s, "Indirizzo", SEDE["indirizzo"])
    sub(s, "CAP", SEDE["cap"])
    sub(s, "Comune", SEDE["comune"])
    sub(s, "Provincia", SEDE["provincia"])
    sub(s, "Nazione", "IT")
    rea = sub(cp, "IscrizioneREA")
    sub(rea, "Ufficio", EMP["rea_ufficio"])
    sub(rea, "NumeroREA", EMP["rea_numero"])
    sub(rea, "CapitaleSociale", f2(EMP["capitale_sociale"]))
    sub(rea, "SocioUnico", "SU")
    sub(rea, "StatoLiquidazione", "LN")
    c = sub(cp, "Contatti")
    sub(c, "Telefono", TEL.replace("+39 ", "").replace(" ", ""))
    sub(c, "Email", MAILBOX["amministrazione"])


def _cessionario_medivalle(parent):
    cc = sub(parent, "CessionarioCommittente")
    da = sub(cc, "DatiAnagrafici")
    idf = sub(da, "IdFiscaleIVA")
    sub(idf, "IdPaese", "IT")
    sub(idf, "IdCodice", PIVA)
    sub(da, "CodiceFiscale", PIVA)
    sub(sub(da, "Anagrafica"), "Denominazione", RAGIONE)
    s = sub(cc, "Sede")
    sub(s, "Indirizzo", SEDE["indirizzo"])
    sub(s, "CAP", SEDE["cap"])
    sub(s, "Comune", SEDE["comune"])
    sub(s, "Provincia", SEDE["provincia"])
    sub(s, "Nazione", "IT")


def _cliente(parent, code):
    c = CLI[code]
    cc = sub(parent, "CessionarioCommittente")
    da = sub(cc, "DatiAnagrafici")
    idf = sub(da, "IdFiscaleIVA")
    sub(idf, "IdPaese", "IT")
    sub(idf, "IdCodice", c["partita_iva"])
    sub(da, "CodiceFiscale", c["codice_fiscale"])
    sub(sub(da, "Anagrafica"), "Denominazione", c["ragione_sociale"])
    s = sub(cc, "Sede")
    sub(s, "Indirizzo", c["indirizzo"])
    sub(s, "CAP", c["cap"])
    sub(s, "Comune", c["comune"])
    sub(s, "Provincia", c["provincia"])
    sub(s, "Nazione", "IT")


def _fornitore(parent, code):
    s = SUP[code]
    cp = sub(parent, "CedentePrestatore")
    da = sub(cp, "DatiAnagrafici")
    idf = sub(da, "IdFiscaleIVA")
    sub(idf, "IdPaese", s["partita_iva"][:2])
    sub(idf, "IdCodice", s["partita_iva"][2:])
    if s["paese"] == "IT":
        sub(da, "CodiceFiscale", s["partita_iva"][2:])
    sub(sub(da, "Anagrafica"), "Denominazione", s["ragione_sociale"])
    if s["paese"] == "IT":
        sub(da, "RegimeFiscale", "RF01")
    se = sub(cp, "Sede")
    sub(se, "Indirizzo", s["indirizzo"])
    sub(se, "CAP", s["cap"] if s["paese"] == "IT" else "00000")
    sub(se, "Comune", s["citta"])
    if s["paese"] == "IT":
        sub(se, "Provincia", {"Piacenza": "PC", "Mirandola": "MO"}.get(s["citta"], "BO"))
    sub(se, "Nazione", s["paese"])
    if s["paese"] == "IT":
        r = R("rea", code)
        prov = {"Piacenza": "PC", "Mirandola": "MO"}.get(s["citta"], "BO")
        rea = sub(cp, "IscrizioneREA")
        sub(rea, "Ufficio", prov)
        sub(rea, "NumeroREA", str(r.randint(100000, 420000)))
        if code in ("M01",):
            sub(rea, "CapitaleSociale", "2500000.00")
        sub(rea, "StatoLiquidazione", "LN")


# ------------------------------------------------------------------ issued invoices
def invoice_xml(inv):
    c = CLI[inv["cliente"]]
    fmt = inv["formato"]
    root = etree.Element(f"{{{NS_P}}}FatturaElettronica", nsmap={"ds": NS_DS, "p": NS_P, "xsi": NS_XSI}, versione=fmt)
    root.set(f"{{{NS_XSI}}}schemaLocation", SCHEMA_LOC)
    hdr = sub(root, "FatturaElettronicaHeader")
    dt_ = sub(hdr, "DatiTrasmissione")
    it = sub(dt_, "IdTrasmittente")
    sub(it, "IdPaese", "IT")
    sub(it, "IdCodice", PIVA)
    sub(dt_, "ProgressivoInvio", inv["nome_file"].split("_")[1].split(".")[0])
    sub(dt_, "FormatoTrasmissione", fmt)
    sub(dt_, "CodiceDestinatario", inv["codice_destinatario"])
    ct = sub(dt_, "ContattiTrasmittente")
    sub(ct, "Email", MAILBOX["amministrazione"])
    if inv["codice_destinatario"] == "0000000" and c["pec"]:
        sub(dt_, "PECDestinatario", c["pec"])
    _cedente_medivalle(hdr)
    _cliente(hdr, inv["cliente"])
    body = sub(root, "FatturaElettronicaBody")
    dg = sub(body, "DatiGenerali")
    dgd = sub(dg, "DatiGeneraliDocumento")
    sub(dgd, "TipoDocumento", inv["tipo_documento"])
    sub(dgd, "Divisa", "EUR")
    sub(dgd, "Data", inv["data"])
    sub(dgd, "Numero", inv["numero"])
    sub(dgd, "ImportoTotaleDocumento", f2(inv["totale"]))
    caus = inv["causale"]
    if not caus and inv["tipo_documento"] == "TD01" and inv["contratto"]:
        ctr = CTR[inv["contratto"]]
        caus = (f"Fornitura di dispositivi medici - contratto {'lotto ' + ctr['lotto'] + ' ' if ctr['lotto'] else ''}"
                f"CIG {ctr['cig']} - ordine NSO {inv['rif_ordine_cliente']} del {d_it(inv['data_ordine'])}")
        if inv.get("rif_ordine_cliente_omesso") == "true":
            caus = f"Fornitura di dispositivi medici - CIG {ctr['cig']}"
    for ch in _chunks(caus):
        sub(dgd, "Causale", ch)
    lines = ILINES[inv["id"]]
    ddts = [x for x in inv["ddt"].split("|") if x]
    # order and contract references
    if c["tipo"] == "pubblico" and inv["ordine"]:
        if inv.get("rif_ordine_cliente_omesso") == "true":
            dc = sub(dg, "DatiContratto")
            sub(dc, "IdDocumento", CTR[inv["contratto"]]["gara"] or "AFFIDAMENTO")
            sub(dc, "CodiceCIG", inv["cig"])
        else:
            do = sub(dg, "DatiOrdineAcquisto")
            sub(do, "IdDocumento", inv["rif_ordine_cliente"])
            sub(do, "Data", inv["data_ordine"])
            sub(do, "CodiceCIG", inv["cig"])
    elif inv["ordine"] and ORD[inv["ordine"]]["rif_cliente"]:
        do = sub(dg, "DatiOrdineAcquisto")
        sub(do, "IdDocumento", ORD[inv["ordine"]]["rif_cliente"])
        sub(do, "Data", ORD[inv["ordine"]]["data"])
    if inv["tipo_documento"] == "TD04" and inv["fattura_collegata"]:
        ref = INV_BY[inv["fattura_collegata"]]
        fc = sub(dg, "DatiFattureCollegate")
        sub(fc, "IdDocumento", ref["numero"])
        sub(fc, "Data", ref["data"])
        if ref["cig"]:
            sub(fc, "CodiceCIG", ref["cig"])
    for dn in ddts:
        d = DDT[dn]
        x = sub(dg, "DatiDDT")
        sub(x, "NumeroDDT", d["numero"])
        sub(x, "DataDDT", d["data"])
        for l in lines:
            if l["ddt"] == dn:
                sub(x, "RiferimentoNumeroLinea", l["riga"])
    if inv["tipo_documento"] == "TD24" or (inv["tipo_documento"] == "TD01" and ddts):
        tr = sub(dg, "DatiTrasporto")
        sub(tr, "CausaleTrasporto", "Vendita")
        sub(tr, "TipoResa", "DAP")
    # lines
    bs = sub(body, "DatiBeniServizi")
    for l in lines:
        a = ART[l["articolo"]]
        dl = sub(bs, "DettaglioLinee")
        sub(dl, "NumeroLinea", l["riga"])
        ca = sub(dl, "CodiceArticolo")
        sub(ca, "CodiceTipo", "INTERNO")
        sub(ca, "CodiceValore", a["code"])
        ca = sub(dl, "CodiceArticolo")
        sub(ca, "CodiceTipo", "DM1")
        sub(ca, "CodiceValore", a["repertorio"])
        desc = f"{a['descrizione']} - REF {a['ref']} - Lotto {l['lotto']} Scad. {d_it(l['scadenza_lotto'])}"
        sub(dl, "Descrizione", desc[:1000])
        sub(dl, "Quantita", f"{Decimal(l['qta']).quantize(Decimal('0.01'))}")
        sub(dl, "UnitaMisura", a["um"])
        sub(dl, "PrezzoUnitario", fp(l["prezzo"]))
        sub(dl, "PrezzoTotale", f2(l["totale"]))
        sub(dl, "AliquotaIVA", f2(l["aliquota"]))
        ag = sub(dl, "AltriDatiGestionali")
        sub(ag, "TipoDato", "LOTTO")
        sub(ag, "RiferimentoTesto", l["lotto"])
        sub(ag, "RiferimentoData", l["scadenza_lotto"])
        ag = sub(dl, "AltriDatiGestionali")
        sub(ag, "TipoDato", "UDI-DI")
        sub(ag, "RiferimentoTesto", a["udi_di"])
    split = inv["split_payment"] == "true"
    for rate in ("4", "22"):
        imp = dec(inv["imponibile_04"] if rate == "4" else inv["imponibile_22"])
        if inv["tipo_documento"] == "TD04":
            imp = m2(sum(dec(l["totale"]) for l in lines if l["aliquota"] == rate))
        if imp == 0:
            continue
        r = sub(bs, "DatiRiepilogo")
        sub(r, "AliquotaIVA", f2(rate))
        sub(r, "ImponibileImporto", f2(imp))
        sub(r, "Imposta", f2(m2(imp * Decimal(rate) / 100)))
        sub(r, "EsigibilitaIVA", "S" if split else "I")
        if split:
            sub(r, "RiferimentoNormativo", "Scissione dei pagamenti art. 17-ter DPR 633/1972")
    if inv["tipo_documento"] != "TD04":
        dp = sub(body, "DatiPagamento")
        sub(dp, "CondizioniPagamento", "TP02")
        det = sub(dp, "DettaglioPagamento")
        sub(det, "Beneficiario", RAGIONE)
        sub(det, "ModalitaPagamento", inv["modalita"])
        sub(det, "DataScadenzaPagamento", inv["scadenza"])
        sub(det, "ImportoPagamento", f2(inv["da_incassare"]))
        if inv["modalita"] == "MP12":
            sub(det, "IstitutoFinanziario", BANK2["nome"])
            bk = c["banca_appoggio"]
            sub(det, "ABI", bk.split("ABI ")[1][:5])
            sub(det, "CAB", bk.split("CAB ")[1][:5])
        else:
            sub(det, "IstitutoFinanziario", BANK1["nome"])
            sub(det, "IBAN", BANK1["iban"])
            sub(det, "BIC", BANK1["bic"])
    return xml_bytes(root)


# ------------------------------------------------------------------ SdI messages
def _sig_block(parent, data):
    """An enveloped XML signature block (fictional SdI certificate). Digest = SHA-256 of the unsigned message."""
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "d")
        with open(p, "wb") as f:
            f.write(data)
        sig = subprocess.run(["openssl", "dgst", "-sha256", "-sign", os.path.join(PKI, "sdi.key"), p], check=True,
                             capture_output=True).stdout
    cert = open(os.path.join(PKI, "sdi.crt")).read().split("-----")[2].replace("\n", "")
    s = etree.SubElement(parent, f"{{{NS_DS}}}Signature", Id="Signature1")
    si = etree.SubElement(s, f"{{{NS_DS}}}SignedInfo")
    etree.SubElement(si, f"{{{NS_DS}}}CanonicalizationMethod", Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315")
    etree.SubElement(si, f"{{{NS_DS}}}SignatureMethod", Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256")
    ref = etree.SubElement(si, f"{{{NS_DS}}}Reference", URI="")
    tr = etree.SubElement(ref, f"{{{NS_DS}}}Transforms")
    etree.SubElement(tr, f"{{{NS_DS}}}Transform", Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature")
    etree.SubElement(ref, f"{{{NS_DS}}}DigestMethod", Algorithm="http://www.w3.org/2001/04/xmlenc#sha256")
    etree.SubElement(ref, f"{{{NS_DS}}}DigestValue").text = base64.b64encode(hashlib.sha256(data).digest()).decode()
    etree.SubElement(s, f"{{{NS_DS}}}SignatureValue").text = base64.b64encode(sig).decode()
    ki = etree.SubElement(s, f"{{{NS_DS}}}KeyInfo")
    xd = etree.SubElement(ki, f"{{{NS_DS}}}X509Data")
    etree.SubElement(xd, f"{{{NS_DS}}}X509Certificate").text = cert


def _ts(s):
    """SdI timestamps: 2026-07-07T10:12:44.000+02:00"""
    d = dt.datetime.fromisoformat(s)
    off = "+02:00" if dt.date(2026, 3, 29) <= d.date() < dt.date(2026, 10, 25) else "+01:00"
    return d.strftime("%Y-%m-%dT%H:%M:%S") + ".000" + off


def _msgid(*k):
    return str(R("msgid", *k).randint(10 ** 11, 10 ** 12 - 1))


def sdi_message(inv, n, inv_xml):
    """Notification n (row of sdi_notifiche.csv) for issued invoice inv."""
    tipo = n["tipo"]
    tag = {"RC": "RicevutaConsegna", "NS": "NotificaScarto", "MC": "NotificaMancataConsegna", "NE": "NotificaEsito",
           "DT": "NotificaDecorrenzaTermini"}[tipo]
    root = etree.Element(f"{{{NS_MSG}}}{tag}", nsmap={"ns3": NS_MSG, "ds": NS_DS}, versione="1.0")
    sub(root, "IdentificativoSdI", inv["id_sdi"])
    sub(root, "NomeFile", inv["nome_file"])
    if tipo in ("RC", "NS", "MC"):
        sub(root, "Hash", hashlib.sha256(inv_xml).hexdigest())
    sent = dt.datetime.fromisoformat(inv["data_invio"] + "T09:00:00")
    rec = dt.datetime.fromisoformat(n["data_ora"]) - dt.timedelta(minutes=R("rx", inv["id"], tipo).randint(4, 48))
    if tipo in ("RC", "NS", "MC"):
        sub(root, "DataOraRicezione", _ts(min(rec, dt.datetime.fromisoformat(n["data_ora"])).isoformat()))
    if tipo == "RC":
        sub(root, "DataOraConsegna", _ts(n["data_ora"]))
        dst = sub(root, "Destinatario")
        sub(dst, "Codice", inv["codice_destinatario"])
        sub(dst, "Descrizione", CLI[inv["cliente"]]["ragione_sociale"] if CLI[inv["cliente"]]["tipo"] == "pubblico"
            else "Destinatario: canale accreditato")
    if tipo == "NS":
        le = sub(root, "ListaErrori")
        e = sub(le, "Errore")
        sub(e, "Codice", n["errore"])
        sub(e, "Descrizione", n["descrizione"])
        sub(e, "Suggerimento", "Verificare il codice ufficio del destinatario sull'Indice delle Pubbliche Amministrazioni (IPA)")
    if tipo == "MC":
        sub(root, "Descrizione", n["descrizione"])
    if tipo == "NE":
        ec = sub(root, "EsitoCommittente")
        sub(ec, "IdentificativoSdI", inv["id_sdi"])
        rf = sub(ec, "RiferimentoFattura")
        sub(rf, "NumeroFattura", inv["numero"])
        sub(rf, "AnnoFattura", inv["data"][:4])
        sub(ec, "Esito", n["esito"])
        if n["descrizione"]:
            sub(ec, "Descrizione", n["descrizione"])
        sub(ec, "MessageIdCommittente", _msgid("mc", inv["id"]))
    if tipo == "DT":
        rf = sub(root, "RiferimentoFattura")
        sub(rf, "NumeroFattura", inv["numero"])
        sub(rf, "AnnoFattura", inv["data"][:4])
        sub(root, "Descrizione", "Notifica di decorrenza termini: trascorsi 15 giorni dalla consegna senza esito del committente")
    sub(root, "MessageId", _msgid(inv["id"], tipo))
    if tipo == "MC":
        sub(root, "Note", "Il file e' stato messo a disposizione del cessionario/committente nella sua area riservata")
    unsigned = etree.tostring(root)
    _sig_block(root, unsigned)
    return xml_bytes(root)


def _month_dir(base, d):
    return out(SDI, base, d[:7])


def attive():
    n = 0
    invs = sorted(INV, key=lambda i: (i["data_invio"], i["nome_file"]))
    if sample():
        want = {}
        for i in invs:
            key = (i["formato"], i["tipo_documento"])
            want.setdefault(key, i)
        for t in ("NS", "MC", "NE", "DT"):
            for i in invs:
                if any(s["tipo"] == t for s in SDIN[i["id"]]):
                    want.setdefault(("sdi", t), i)
                    break
        seen, invs = set(), []
        for i in want.values():
            if i["id"] not in seen:
                seen.add(i["id"])
                invs.append(i)
    for inv in invs:
        x = invoice_xml(inv)
        folder = _month_dir("Fatture attive", inv["data_invio"])
        p = os.path.join(folder, inv["nome_file"])
        D.write_bytes(p, x)
        REG.add("fatture_attive", p, fattura=inv["id"], numero=inv["numero"], tipo="fattura", tipo_documento=inv["tipo_documento"],
                cliente=inv["cliente"])
        n += 1
        for s in SDIN[inv["id"]]:
            m = sdi_message(inv, s, x)
            fn = inv["nome_file"].replace(".xml", f"_{s['tipo']}_001.xml")
            p = os.path.join(folder, fn)
            D.write_bytes(p, m)
            REG.add("fatture_attive", p, fattura=inv["id"], numero=inv["numero"], tipo=f"notifica_{s['tipo']}",
                    tipo_documento=inv["tipo_documento"], cliente=inv["cliente"])
            n += 1
    return n


# ------------------------------------------------------------------ received invoices (Italian suppliers through the SdI)
def passive_xml(pi):
    s = SUP[pi["fornitore"]]
    root = etree.Element(f"{{{NS_P}}}FatturaElettronica", nsmap={"ds": NS_DS, "p": NS_P, "xsi": NS_XSI}, versione="FPR12")
    root.set(f"{{{NS_XSI}}}schemaLocation", SCHEMA_LOC)
    hdr = sub(root, "FatturaElettronicaHeader")
    dt_ = sub(hdr, "DatiTrasmissione")
    it = sub(dt_, "IdTrasmittente")
    sub(it, "IdPaese", "IT")
    sub(it, "IdCodice", s["partita_iva"][2:])
    sub(dt_, "ProgressivoInvio", pi["nome_file"].split("_")[1].split(".")[0])
    sub(dt_, "FormatoTrasmissione", "FPR12")
    sub(dt_, "CodiceDestinatario", RECV_CODE)
    _fornitore(hdr, pi["fornitore"])
    _cessionario_medivalle(hdr)
    body = sub(root, "FatturaElettronicaBody")
    dg = sub(body, "DatiGenerali")
    dgd = sub(dg, "DatiGeneraliDocumento")
    sub(dgd, "TipoDocumento", "TD01")
    sub(dgd, "Divisa", "EUR")
    sub(dgd, "Data", pi["data"])
    sub(dgd, "Numero", pi["numero"])
    sub(dgd, "ImportoTotaleDocumento", f2(pi["totale"]))
    lines = PILINES[pi["id"]]
    if s["tipo"] == "fabbricante":
        sub(dgd, "Causale", "Vendita dispositivi medici come da DDT")
        by = {}
        for l in lines:
            by.setdefault(l["ddt_fornitore"], []).append(l["riga"])
        for dn, rr in by.items():
            x = sub(dg, "DatiDDT")
            sub(x, "NumeroDDT", dn.replace("DDT ", ""))
            car = CAR.get(pi["carichi"].split("|")[0]) if pi["carichi"] else None
            sub(x, "DataDDT", car["data_ddt_fornitore"] if car else pi["data"])
            for r in rr:
                sub(x, "RiferimentoNumeroLinea", r)
    bs = sub(body, "DatiBeniServizi")
    for l in lines:
        dl = sub(bs, "DettaglioLinee")
        sub(dl, "NumeroLinea", l["riga"])
        if l["articolo"]:
            ca = sub(dl, "CodiceArticolo")
            sub(ca, "CodiceTipo", "COD.FORN.")
            sub(ca, "CodiceValore", ART[l["articolo"]]["ref"])
            ca = sub(dl, "CodiceArticolo")
            sub(ca, "CodiceTipo", "DM1")
            sub(ca, "CodiceValore", ART[l["articolo"]]["repertorio"])
        sub(dl, "Descrizione", l["descrizione"] + (f" - LOTTO {l['lotto']}" if l["lotto"] else ""))
        sub(dl, "Quantita", f"{Decimal(l['qta']).quantize(Decimal('0.01'))}")
        if l["articolo"]:
            sub(dl, "UnitaMisura", "PZ" if ART[l["articolo"]]["um"] == "PZ" else "CF")
        sub(dl, "PrezzoUnitario", fp(l["prezzo"]))
        sub(dl, "PrezzoTotale", f2(l["totale"]))
        sub(dl, "AliquotaIVA", f2(l["aliquota"]))
        if l["lotto"]:
            ag = sub(dl, "AltriDatiGestionali")
            sub(ag, "TipoDato", "LOTTO")
            sub(ag, "RiferimentoTesto", l["lotto"])
    rates = {}
    for l in lines:
        rates[l["aliquota"]] = rates.get(l["aliquota"], Decimal("0")) + dec(l["totale"])
    for rate, imp in sorted(rates.items()):
        r = sub(bs, "DatiRiepilogo")
        sub(r, "AliquotaIVA", f2(rate))
        sub(r, "ImponibileImporto", f2(imp))
        sub(r, "Imposta", f2(m2(imp * Decimal(rate) / 100)))
        sub(r, "EsigibilitaIVA", "I")
    dp = sub(body, "DatiPagamento")
    sub(dp, "CondizioniPagamento", "TP02")
    det = sub(dp, "DettaglioPagamento")
    sub(det, "ModalitaPagamento", "MP05")
    sub(det, "DataScadenzaPagamento", pi["scadenza"])
    sub(det, "ImportoPagamento", f2(pi["totale"]))
    sub(det, "IBAN", s["iban"])
    return xml_bytes(root)


def metadata_xml(pi, inv_bytes):
    root = etree.Element(f"{{{NS_MSG}}}FileMetadati", nsmap={"ns3": NS_MSG}, versione="1.0")
    sub(root, "IdentificativoSdI", pi["id_sdi"])
    sub(root, "NomeFile", pi["nome_file"])
    sub(root, "Hash", hashlib.sha256(inv_bytes).hexdigest())
    sub(root, "CodiceDestinatario", RECV_CODE)
    sub(root, "Formato", "FPR12")
    sub(root, "TentativiInvio", "1")
    sub(root, "MessageId", _msgid("mt", pi["id"]))
    return xml_bytes(root)


SIGNER = {"M01": "firma_valtrebbia", "M03": "firma_arnoldi", "S03": "firma_ecoservizi", "S09": "firma_vigilanza"}


def passive_file_bytes(pi):
    x = passive_xml(pi)
    return cms_sign(x, SIGNER[pi["fornitore"]]) if pi["canale"] == "sdi_p7m" else x


# ------------------------------------------------------------------ PDFs: courtesy copies and EU suppliers' invoices
mm = D.mm

COURTESY_NAME = {"M01": "FT {num} Valtrebbia.pdf", "M02": "Orthelia_FT{n}.pdf", "M03": "Fattura n. {num} del {d}.pdf",
                 "S01": "TSE_fattura_{n}.pdf", "S02": "Fattura canone {mese}.pdf", "S03": "FPR {n}-26.pdf",
                 "S04": "Parcella {num}.pdf", "S05": "GE_FV_{n}.pdf", "S06": "Pulinova fatt {n}.pdf",
                 "S07": "Bolletta_{n}.pdf", "S08": "CB_{n}.pdf", "S09": "VNR fattura {n}.pdf"}


def _supplier_lh(code):
    s = SUP[code]
    col = {"M01": "#1E5AA8", "M02": "#3B3B3B", "M03": "#2E7D32", "S01": "#C62828", "S02": "#5D4037", "S03": "#00796B",
           "S04": "#283593", "S05": "#E65100", "S06": "#0277BD", "S07": "#F9A825", "S08": "#6A1B9A", "S09": "#37474F",
           "M04": "#004D7A", "M05": "#8E1B3A", "M06": "#1B5E20", "M07": "#13294B", "M08": "#0E6E6E"}.get(code, "#333333")

    def on_page(c, doc):
        w, h = D.A4
        c.setFillColor(D.colors.HexColor(col))
        c.rect(18 * mm, h - 24 * mm, 3 * mm, 12 * mm, stroke=0, fill=1)
        c.setFillColor(D.colors.HexColor("#111111"))
        c.setFont("Helvetica-Bold", 12)
        c.drawString(23 * mm, h - 17 * mm, D.safe(s["ragione_sociale"]))
        c.setFont("Helvetica", 7)
        c.drawString(23 * mm, h - 21 * mm, D.safe(sup_line(code)))
        c.drawString(23 * mm, h - 24.5 * mm, D.safe(f"P.IVA / VAT {s['partita_iva']} - {s['email_dominio']}"))
    return on_page


def sup_line(code):
    s = SUP[code]
    return ", ".join([s["indirizzo"], f"{s['cap']} {s['citta']}"] + ([{"DE": "Deutschland", "IE": "Ireland", "DK": "Denmark"}[s["paese"]]]
                                                                  if s["paese"] != "IT" else []))


def courtesy_pdf(pi):
    s = SUP[pi["fornitore"]]
    S = D.styles(8.5)
    story = [D.Spacer(1, 14 * mm), D.P("COPIA DI CORTESIA - documento privo di valenza fiscale", "b", S=S),
             D.P("L'originale della fattura elettronica è stato trasmesso tramite il Sistema di Interscambio ed è disponibile "
                 "nella Sua area riservata del sito dell'Agenzia delle Entrate (art. 21 DPR 633/1972).", "s", S=S), D.Spacer(1, 4 * mm)]
    story.append(D.kv_table([("Fattura n.", pi["numero"]), ("Data", d_it(pi["data"])), ("Cliente", RAGIONE),
                             ("Indirizzo", f"{SEDE['indirizzo']}, {SEDE['cap']} {SEDE['comune']} (BO)"),
                             ("P.IVA cliente", PIVA), ("Cod. destinatario", RECV_CODE),
                             ("Rif. DDT", pi["ddt_fornitore"].replace("|", ", ") or "-")], [35 * mm, 120 * mm], S=S))
    story.append(D.Spacer(1, 5 * mm))
    rows = [["Codice", "Descrizione", "Lotto", "Q.tà", "Prezzo", "Importo", "IVA"]]
    for l in PILINES[pi["id"]]:
        rows.append([ART[l["articolo"]]["ref"] if l["articolo"] else "", l["descrizione"], l["lotto"], D.num(l["qta"], 0 if l["articolo"] else 2),
                     D.num(dec(l["prezzo"]), 4 if dec(l["prezzo"]) < 1 else 2), D.num(dec(l["totale"])), f"{l['aliquota']}%"])
    story.append(D.table(rows, [24 * mm, 70 * mm, 20 * mm, 14 * mm, 16 * mm, 20 * mm, 10 * mm], right=(3, 4, 5), font_size=7.2, S=S))
    story.append(D.Spacer(1, 4 * mm))
    story.append(D.kv_table([("Imponibile", "€ " + D.num(dec(pi["imponibile"]))), ("IVA", "€ " + D.num(dec(pi["iva"]))),
                             ("Totale documento", "€ " + D.num(dec(pi["totale"]))),
                             ("Pagamento", f"Bonifico bancario - scadenza {d_it(pi['scadenza'])}"),
                             ("IBAN", fmt_iban(s["iban"]))], [35 * mm, 90 * mm], S=S))
    return D.pdf_bytes(story, title=f"Fattura {pi['numero']}", author=s["ragione_sociale"], creator="Gestionale",
                       on_page=_supplier_lh(pi["fornitore"]), margins=(18, 18, 24, 20))


def eu_invoice_pdf(pi):
    """Invoices of the EU manufacturers: German (M04-M06) or English (M07-M08), intra-Community supply."""
    s = SUP[pi["fornitore"]]
    de = s["lingua"] == "de"
    S = D.styles(8.3)
    lines = PILINES[pi["id"]]
    title = "RECHNUNG" if de else "INVOICE"
    dfmt = d_de if de else (lambda x: dd(x).strftime("%d/%m/%Y"))
    meta = [("Rechnungsnummer" if de else "Invoice no.", pi["numero"]), ("Rechnungsdatum" if de else "Invoice date", dfmt(pi["data"])),
            ("Kundennummer" if de else "Customer account", f"{R('kd', pi['fornitore']).randint(10000, 99999)}"),
            ("Lieferschein(e)" if de else "Delivery note(s)", pi["ddt_fornitore"].replace("|", ", ")),
            ("Ihre USt-IdNr." if de else "Your VAT no.", "IT" + PIVA), ("Unsere USt-IdNr." if de else "Our VAT no.", s["partita_iva"]),
            ("Lieferbedingung" if de else "Incoterms", "DAP Granarolo dell'Emilia (Incoterms 2020)")]
    story = [D.Spacer(1, 16 * mm),
             D.P(f"{RAGIONE}\n{EMP['magazzino']['indirizzo']}\n{EMP['magazzino']['cap']} {EMP['magazzino']['comune']} (BO)\nItalia" if de else
                 f"{RAGIONE}\n{EMP['magazzino']['indirizzo']}\n{EMP['magazzino']['cap']} {EMP['magazzino']['comune']} (BO)\nItaly", "n", S=S),
             D.Spacer(1, 6 * mm), D.P(title, "h1", S=S), D.kv_table(meta, [38 * mm, 120 * mm], S=S), D.Spacer(1, 5 * mm)]
    hdr = ["Pos.", "Art.-Nr." if de else "REF", "Bezeichnung" if de else "Description", "Charge" if de else "Lot", "Menge" if de else "Qty",
           "Einzelpreis EUR" if de else "Unit price EUR", "Betrag EUR" if de else "Amount EUR"]
    rows = [hdr]
    for l in lines:
        price = dec(l["prezzo"])
        f = (lambda x, k=2: D.num(x, k)) if de else (lambda x, k=2: D.num_en(x, k))
        rows.append([l["riga"], ART[l["articolo"]]["ref"], FOREIGN_DESC[l["articolo"]], l["lotto"] or "-",
                     f(l["qta"], 0), f(price, 4 if price < 1 else 2), f(dec(l["totale"]))])
    story.append(D.table(rows, [9 * mm, 24 * mm, 66 * mm, 22 * mm, 14 * mm, 20 * mm, 20 * mm], right=(4, 5, 6), font_size=7, S=S))
    tot = dec(pi["imponibile"])
    fm = (lambda x: D.num(x)) if de else (lambda x: D.num_en(x))
    story += [D.Spacer(1, 4 * mm),
              D.kv_table([("Nettobetrag" if de else "Net amount", "EUR " + fm(tot)), ("USt. 0 %" if de else "VAT 0 %", "EUR 0,00" if de else "EUR 0.00"),
                          ("Rechnungsbetrag" if de else "Total due", "EUR " + fm(tot))], [40 * mm, 40 * mm], S=S),
              D.Spacer(1, 4 * mm),
              D.P("Steuerfreie innergemeinschaftliche Lieferung gemäß § 4 Nr. 1 b i.V.m. § 6a UStG. Steuerschuldnerschaft des "
                  "Leistungsempfängers (Reverse Charge, Art. 138 MwStSystRL)." if de else
                  "Intra-Community supply of goods exempt from VAT, Article 138 of Council Directive 2006/112/EC. "
                  "VAT to be accounted for by the recipient (reverse charge).", "s", S=S),
              D.P((f"Zahlbar innerhalb von {s['giorni_pagamento']} Tagen ohne Abzug bis {d_de(pi['scadenza'])}. "
                   f"Bankverbindung: IBAN {fmt_iban(s['iban'])}." if de else
                   f"Payment terms: {s['giorni_pagamento']} days net, due {dd(pi['scadenza']).strftime('%d/%m/%Y')}. "
                   f"Bank: IBAN {fmt_iban(s['iban'])}."), "s", S=S),
              D.P(("Medizinprodukte gemäß Verordnung (EU) 2017/745. Chargenangaben siehe Lieferschein." if de else
                   "Medical devices under Regulation (EU) 2017/745. Lot details as per delivery note."), "xs", S=S)]
    if pi["fornitore"] == "M07":
        story.append(D.P("Legal manufacturer: " + s["fabbricante_legale"], "xs", S=S))
    return D.pdf_bytes(story, title=f"{title} {pi['numero']}", author=s["ragione_sociale"], creator="Microsoft Dynamics 365",
                       on_page=_supplier_lh(pi["fornitore"]), margins=(20, 18, 26, 20),
                       page_numbers="Seite {p} von {n}" if de else "Page {p} of {n}")


EU_NAME = {"M04": "Rechnung_{num}.pdf", "M05": "Kessler Rechnung {num}.pdf", "M06": "RE {num} Medivalle.pdf",
           "M07": "{num}.pdf", "M08": "Invoice {num} - Medivalle Forniture Medicali.pdf"}


def eu_file_name(pi):
    return D.fname(EU_NAME[pi["fornitore"]].format(num=pi["numero"]))


def courtesy_name(pi):
    n = pi["numero"].split("/")[0].replace("FT", "").replace("FPR ", "").replace("FV/", "").replace("R", "")
    return D.fname(COURTESY_NAME[pi["fornitore"]].format(num=pi["numero"].replace("/", "-"), n=n, d=dd(pi["data"]).strftime("%d.%m.%Y"),
                                                         mese=mese(int(pi["data"][:4]), int(pi["data"][5:7]))))


# ------------------------------------------------------------------ TD18
def td18_xml(pi):
    s = SUP[pi["fornitore"]]
    root = etree.Element(f"{{{NS_P}}}FatturaElettronica", nsmap={"ds": NS_DS, "p": NS_P, "xsi": NS_XSI}, versione="FPR12")
    root.set(f"{{{NS_XSI}}}schemaLocation", SCHEMA_LOC)
    hdr = sub(root, "FatturaElettronicaHeader")
    dt_ = sub(hdr, "DatiTrasmissione")
    it = sub(dt_, "IdTrasmittente")
    sub(it, "IdPaese", "IT")
    sub(it, "IdCodice", PIVA)
    sub(dt_, "ProgressivoInvio", pi["td18_file"].split("_")[1].split(".")[0])
    sub(dt_, "FormatoTrasmissione", "FPR12")
    sub(dt_, "CodiceDestinatario", RECV_CODE)
    _fornitore(hdr, pi["fornitore"])
    _cessionario_medivalle(hdr)
    body = sub(root, "FatturaElettronicaBody")
    dg = sub(body, "DatiGenerali")
    dgd = sub(dg, "DatiGeneraliDocumento")
    sub(dgd, "TipoDocumento", "TD18")
    sub(dgd, "Divisa", "EUR")
    sub(dgd, "Data", pi["td18_data"])
    sub(dgd, "Numero", pi["td18"])
    sub(dgd, "ImportoTotaleDocumento", f2(dec(pi["imponibile"]) + dec(pi["td18_iva"])))
    sub(dgd, "Causale", f"Integrazione IVA acquisto intracomunitario di beni - fattura {pi['numero']} del {d_it(pi['data'])} "
                        f"- art. 46 e 47 DL 331/1993")
    fc = sub(dg, "DatiFattureCollegate")
    sub(fc, "IdDocumento", pi["numero"])
    sub(fc, "Data", pi["data"])
    bs = sub(body, "DatiBeniServizi")
    dl = sub(bs, "DettaglioLinee")
    sub(dl, "NumeroLinea", "1")
    sub(dl, "Descrizione", f"Acquisto intracomunitario di dispositivi medici da {s['ragione_sociale']} - fattura n. {pi['numero']}")
    sub(dl, "PrezzoUnitario", f2(pi["imponibile"]))
    sub(dl, "PrezzoTotale", f2(pi["imponibile"]))
    sub(dl, "AliquotaIVA", "22.00")
    r = sub(bs, "DatiRiepilogo")
    sub(r, "AliquotaIVA", "22.00")
    sub(r, "ImponibileImporto", f2(pi["imponibile"]))
    sub(r, "Imposta", f2(pi["td18_iva"]))
    sub(r, "EsigibilitaIVA", "I")
    return xml_bytes(root)


def td18_rc(pi, x):
    root = etree.Element(f"{{{NS_MSG}}}RicevutaConsegna", nsmap={"ns3": NS_MSG, "ds": NS_DS}, versione="1.0")
    sub(root, "IdentificativoSdI", pi["td18_id_sdi"])
    sub(root, "NomeFile", pi["td18_file"])
    sub(root, "Hash", hashlib.sha256(x).hexdigest())
    d = dd(pi["td18_data"])
    r = R("td18rc", pi["id"])
    t = dt.datetime(d.year, d.month, d.day, r.randint(9, 16), r.randint(0, 59), r.randint(0, 59))
    sub(root, "DataOraRicezione", _ts(t.isoformat()))
    sub(root, "DataOraConsegna", _ts((t + dt.timedelta(minutes=r.randint(3, 30))).isoformat()))
    dst = sub(root, "Destinatario")
    sub(dst, "Codice", RECV_CODE)
    sub(dst, "Descrizione", "Destinatario: canale accreditato")
    sub(root, "MessageId", _msgid("td18", pi["id"]))
    _sig_block(root, etree.tostring(root))
    return xml_bytes(root)


def passive():
    n = 0
    pis = sorted(PINV, key=lambda p: (p["data_ricezione"], p["id"]))
    if sample():
        want = {}
        for p in pis:
            want.setdefault(p["canale"], p)
            if p["cortesia_pdf"] == "true":
                want.setdefault("cortesia", p)
        seen, pis = set(), []
        for p in want.values():
            if p["id"] not in seen:
                seen.add(p["id"])
                pis.append(p)
    for pi in pis:
        if pi["canale"].startswith("sdi"):
            folder = _month_dir("Fatture passive", pi["data_ricezione"])
            data = passive_file_bytes(pi)
            p = os.path.join(folder, pi["nome_file"])
            D.write_bytes(p, data)
            REG.add("fatture_passive", p, fattura=pi["id"], fornitore=pi["fornitore"], numero=pi["numero"], tipo=pi["canale"])
            mt = metadata_xml(pi, data)
            base = pi["nome_file"].split(".")[0]
            p = os.path.join(folder, f"{base}_MT_001.xml")
            D.write_bytes(p, mt)
            REG.add("fatture_passive", p, fattura=pi["id"], fornitore=pi["fornitore"], numero=pi["numero"], tipo="metadati_sdi")
            n += 2
            if pi["cortesia_pdf"] == "true":
                p = os.path.join(folder, courtesy_name(pi))
                D.write_bytes(p, courtesy_pdf(pi))
                REG.add("fatture_passive", p, fattura=pi["id"], fornitore=pi["fornitore"], numero=pi["numero"], tipo="copia_cortesia")
                n += 1
        else:
            p = out(SDI, "Fatture passive", "Fornitori UE (PDF via e-mail)", SUP[pi["fornitore"]]["nickname"], eu_file_name(pi))
            D.write_bytes(p, eu_invoice_pdf(pi))
            REG.add("fatture_passive", p, fattura=pi["id"], fornitore=pi["fornitore"], numero=pi["numero"], tipo="pdf_fornitore_ue")
            x = td18_xml(pi)
            folder = _month_dir("Autofatture TD18", pi["td18_data"])
            p = os.path.join(folder, pi["td18_file"])
            D.write_bytes(p, x)
            REG.add("fatture_passive", p, fattura=pi["id"], fornitore=pi["fornitore"], numero=pi["td18"], tipo="td18")
            p = os.path.join(folder, pi["td18_file"].replace(".xml", "_RC_001.xml"))
            D.write_bytes(p, td18_rc(pi, x))
            REG.add("fatture_passive", p, fattura=pi["id"], fornitore=pi["fornitore"], numero=pi["td18"], tipo="td18_notifica_RC")
            n += 3
    return n


def run():
    return attive() + passive()


# ------------------------------------------------------------------ Medivalle's own courtesy copy of an issued invoice (TeamSystem print)
def active_invoice_pdf(inv):
    from .base import medivalle_letterhead
    c = CLI[inv["cliente"]]
    S = D.styles(8)
    tipo = {"TD01": "FATTURA", "TD24": "FATTURA DIFFERITA", "TD04": "NOTA DI CREDITO"}[inv["tipo_documento"]]
    story = [D.Spacer(1, 10 * mm),
             D.table([[D.P(f"{tipo} N. {inv['numero']} DEL {d_it(inv['data'])}", "h2", S=S),
                       D.P(f"Spett.le\n{c['ragione_sociale']}\n{c['indirizzo']}\n{c['cap']} {c['comune']} ({c['provincia']})\n"
                           f"P.IVA {c['partita_iva']} - C.F. {c['codice_fiscale']}\nCod. destinatario {inv['codice_destinatario']}", "n", S=S)]],
                     [90 * mm, 84 * mm], header=False, grid=False),
             D.Spacer(1, 3 * mm),
             D.P("COPIA DI CORTESIA - Documento privo di valenza fiscale. L'originale è disponibile nell'area riservata "
                 "\"Fatture e Corrispettivi\" dell'Agenzia delle Entrate.", "s", S=S), D.Spacer(1, 3 * mm)]
    ddts = [DDT[x] for x in inv["ddt"].split("|") if x]
    if ddts:
        story.append(D.P("Rif. DDT: " + ", ".join(f"n. {d['numero']} del {d_it(d['data'])}" for d in ddts), "s", S=S))
    rows = [["Codice", "Descrizione", "Lotto", "Scad.", "Q.tà", "UM", "Prezzo", "Importo", "IVA"]]
    for l in ILINES[inv["id"]]:
        rows.append([l["articolo"], ART[l["articolo"]]["descrizione"], l["lotto"], d_it(l["scadenza_lotto"]), D.num(l["qta"], 0),
                     l["um"], D.num(dec(l["prezzo"]), 4 if dec(l["prezzo"]) < 1 else 2), D.num(dec(l["totale"])), l["aliquota"]])
    story.append(D.table(rows, [22 * mm, 62 * mm, 19 * mm, 15 * mm, 12 * mm, 7 * mm, 14 * mm, 17 * mm, 7 * mm],
                         right=(4, 6, 7), font_size=6.6, S=S))
    story += [D.Spacer(1, 4 * mm),
              D.kv_table([("Imponibile", "€ " + D.num(dec(inv["imponibile"]))), ("IVA", "€ " + D.num(dec(inv["iva"]))),
                          ("Totale documento", "€ " + D.num(dec(inv["totale"]))),
                          ("Pagamento", f"{inv['pagamento']} - scadenza {d_it(inv['scadenza'])}" if inv["scadenza"] else "-"),
                          ("Coordinate", f"{BANK1['nome']} - IBAN {fmt_iban(BANK1['iban'])}")], [35 * mm, 120 * mm], S=S)]
    return D.pdf_bytes(story, title=f"{tipo} {inv['numero']}", author=RAGIONE, creator="TeamSystem",
                       on_page=medivalle_letterhead(), margins=(18, 18, 30, 20), page_numbers="Pag. {p} di {n}")
