"""Logistics on the server (Archivos - Server/Logistica).

- DDT emessi/<aaaa-mm>/: every delivery note printed from TeamSystem (DPR 472/1996 fields, lot, expiry, UDI-DI and
  register number per line); about 8% are instead the scan of the copy signed by the customer on delivery.
- DDT fornitori (scansioni)/: one multi-page scan a month with the suppliers' own delivery notes (Italian DDT, German
  Lieferschein, English delivery notes), stamped on receipt. They show the quantities really delivered.

ddt_pdf_bytes(ddt_id) gives the clean PDF of a DDT (for emails)."""
import datetime as dt
import os
import tempfile
from collections import defaultdict

from reportlab.platypus import Spacer, PageBreak, Table, TableStyle

from .base import (D, R, out, SRV, REG, sample, ART, SUP, CLI, DDT, DLINES, ORD, CAR, CARL, LOT, RAGIONE, PIVA, SEDE_TXT,
                   MAG_TXT, TEL, FAX, WEB, dd, d_it, d_de, d_en, MESI, TEAM, medivalle_letterhead)
from .qualita import item_name, MFR_LANG

mm = D.mm
LOG = ("Logistica",)


def _St(base=7.8):
    return D.styles(base)


def _box(rows, widths, St, bg=None, font=7.6):
    t = D.table(rows, widths, header=False, font_size=font, S=St, pad=2)
    if bg:
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), D.colors.HexColor(bg))]))
    return t


# ------------------------------------------------------------------ Medivalle DDT
def ddt_story(did, signed=False):
    d = DDT[did]
    c = CLI[d["cliente"]]
    o = ORD[d["ordine"]]
    St = _St()
    vet = SUP["S01"]
    title = D.table([["DOCUMENTO DI TRASPORTO", f"N. {d['numero']}", f"del {d_it(d['data'])}"],
                     ["(D.P.R. 472 del 14/08/1996)", "Pag. 1", "Cod. cliente " + c["ts_code"]]],
                    [80 * mm, 45 * mm, 49 * mm], header=False, grid=False, font_size=8.5, S=St, bold_rows=(0,))
    ces = (f"{c['ragione_sociale']}\n{c['indirizzo']}\n{c['cap']} {c['comune']} ({c['provincia']})\n"
           f"P.IVA {c['partita_iva']}" + ("" if c["codice_fiscale"] == c["partita_iva"] else f" - C.F. {c['codice_fiscale']}"))
    dest = d["destinazione"]
    head = D.table([["Cessionario / Destinatario", "Luogo di destinazione"], [ces, dest]], [87 * mm, 87 * mm], font_size=7.8, S=St)
    ref = [["Causale del trasporto", "Vendita", "Ns. rif. ordine", f"{o['id']} del {d_it(o['data'])}"]]
    if o["canale"] == "NSO":
        ref.append(["Vs. ordine (NSO)", o["rif_cliente"], "CIG", o["cig"]])
    elif o["rif_cliente"]:
        ref.append(["Vs. riferimento", o["rif_cliente"], "Agente", "M. Esposito" if c["agente"] == "mv05" else "L. Ricci"])
    else:
        ref.append(["Vs. riferimento", "ordine " + {"email": "via e-mail", "telefono": "telefonico", "agente": "tramite agente"}[o["canale"]]
                    + f" del {d_it(o['data'])}", "Agente", "M. Esposito" if c["agente"] == "mv05" else "L. Ricci"])
    reft = D.table(ref, [32 * mm, 55 * mm, 25 * mm, 62 * mm], header=False, font_size=7.6, S=St)
    rows = [["Codice", "Descrizione", "Lotto", "Scadenza", "UM", "Quantità"]]
    for l in DLINES[did]:
        a = ART[l["articolo"]]
        desc = (f"{a['descrizione']}\nREF {a['ref']} · UDI-DI (01){a['udi_di']} · RDM {a['repertorio']} · CND {a['cnd']} · "
                f"Cl. {a['classe']}")
        rows.append([a["code"], desc, l["lotto"], d_it(l["scadenza"]), a["um"], D.num(int(l["qta"]), 0)])
    lines = D.table(rows, [24 * mm, 88 * mm, 22 * mm, 17 * mm, 8 * mm, 15 * mm], right=(5,), font_size=7.2, S=St, zebra=True)
    tot_pz = sum(int(l["qta"]) for l in DLINES[did])
    sig_dest = ""
    if signed:
        r = R("sign", did)
        arr = dd(d["data"]) + dt.timedelta(days=0 if r.random() < 0.7 else 1)
        sig_dest = D.table([[D.Stamp(["MERCE RICEVUTA", "con riserva di verifica", d_it(arr)], seed=did, w=44 * mm, h_=15 * mm,
                                     color="#1F3F8F")], [D.Signature(("dest", did), w=36 * mm, h_=10 * mm)]],
                           [50 * mm], header=False, grid=False, S=St)
    trasp = D.table([
        ["Trasporto a cura del", "Vettore", "Porto", "Franco", "Aspetto esteriore dei beni", "Scatole"],
        ["Vettore", f"{vet['ragione_sociale']}\n{vet['indirizzo']}, {vet['cap']} {vet['citta']} - P.IVA {vet['partita_iva'][2:]}\n"
         f"Iscr. Albo Autotrasportatori BO/{R('albo').randint(1000000, 1999999)}", "N. colli", d["colli"], "Peso lordo kg", D.num(d["peso_kg"])],
        ["Data e ora inizio trasporto", f"{d_it(d['data'])} ore {d['ora_partenza']}", "Totale pezzi/conf.", D.num(tot_pz, 0), "", ""],
    ], [30 * mm, 66 * mm, 20 * mm, 18 * mm, 24 * mm, 16 * mm], header=False, font_size=7.2, S=St)
    sigs = D.table([["Firma del conducente", "Firma del vettore", "Firma del destinatario"],
                    [D.Signature(("drv", did), w=30 * mm, h_=9 * mm), "", sig_dest or ""]],
                   [58 * mm, 58 * mm, 58 * mm], font_size=7.4, S=St)
    notes = ("Annotazioni: dispositivi medici - conservare in luogo asciutto a temperatura compresa tra +5 °C e +30 °C, al riparo "
             "dalla luce solare diretta. Eventuali danni o ammanchi devono essere annotati sul presente documento al momento della "
             "consegna e comunicati entro 8 giorni a commerciale@medivalle-forniture.it.")
    if d["parziale"] == "true":
        notes = "Consegna parziale - il saldo dell'ordine seguirà con DDT successivo. " + notes
    return [title, Spacer(1, 2 * mm), head, Spacer(1, 2 * mm), reft, Spacer(1, 3 * mm), lines, Spacer(1, 3 * mm),
            D.KeepTogether([trasp, Spacer(1, 2 * mm), D.P(notes, "s", St), Spacer(1, 2 * mm), sigs])]


def _ddt_kw(did):
    d = DDT[did]
    return dict(title=f"DDT {d['numero']}", author="TeamSystem", creator="TeamSystem - Stampa documenti",
                on_page=medivalle_letterhead("Magazzino: " + MAG_TXT), margins=(18, 18, 31, 20), page_numbers="Pag. {p} di {n}")


def ddt_pdf_bytes(did):
    return D.pdf_bytes(ddt_story(did), **_ddt_kw(did))


def ddt_filename(did):
    d = DDT[did]
    nick = CLI[d["cliente"]]["nickname"]
    r = R("ddtname", did).random()
    if r < 0.08:
        return f"DDT {d['numero']} firmato.pdf", True
    if r < 0.20:
        return D.fname(f"DDT {d['numero']} - {nick}.pdf"), False
    if r < 0.25:
        return f"ddt{d['numero']}.pdf", False
    return D.fname(f"DDT_{d['numero']}_{nick}.pdf"), False


# ------------------------------------------------------------------ suppliers' delivery notes (monthly scans)
SUP_LH = {
    "M01": ("#005B96", "Valtrebbia Biomedica S.p.A.", "Strada Agazzana 112 - 29122 Piacenza (PC) - Tel. 0523 418 200"),
    "M02": ("#4B4B4B", "ORTHELIA IMPLANTS S.r.l.", "Via Giacomo Brodolini 7 - 41037 Mirandola (MO) - Tel. 0535 611 870"),
    "M03": ("#2E7D32", "ARNOLDI DISPOSITIVI S.r.l.", "Via per Concordia 51 - 41037 Mirandola (MO) - Tel. 0535 24 190"),
    "M04": ("#00507A", "Steriltex Medical GmbH", "Gewerbestraße 18 - 24539 Neumünster - Tel. +49 4321 87 60 0"),
    "M05": ("#B8860B", "Kessler Wundversorgung GmbH", "Hermann-Mitsch-Straße 9 - 79108 Freiburg im Breisgau - Tel. +49 761 151 30"),
    "M06": ("#6A1B9A", "Lindauer Handschuhwerk GmbH", "Kemptener Straße 44 - 88131 Lindau (Bodensee) - Tel. +49 8382 9440"),
    "M07": ("#8B0000", "Haverford Surgical Europe Ltd", "Unit 4, Ringaskiddy Business Park - Ringaskiddy, Co. Cork, P43 X2Y7 - +353 21 437 8800"),
    "M08": ("#00695C", "Nordhavn Respiratory ApS", "Industrivej 21 - 8660 Skanderborg, Denmark - +45 8652 1900"),
}
_SL = {
    "it": dict(t="DOCUMENTO DI TRASPORTO", no="N.", date="del", dest="Destinatario", cons="Luogo di consegna",
               hdr=["Pos.", "Codice", "Descrizione", "Lotto", "Scadenza", "Q.tà", "UM"], caus="Causale: Vendita",
               vet="Vettore: mezzo mittente", colli="Colli", peso="Peso kg", ord="Vs. ordine"),
    "de": dict(t="LIEFERSCHEIN", no="Nr.", date="vom", dest="Empfänger", cons="Lieferanschrift",
               hdr=["Pos.", "Artikel-Nr.", "Bezeichnung", "Charge", "Verfall", "Menge", "Einh."], caus="Lieferbedingung: DAP Granarolo (Incoterms 2020)",
               vet="Spediteur: Spedition Holstein-Süd GmbH", colli="Packstücke", peso="Gewicht kg", ord="Ihre Bestellung"),
    "en": dict(t="DELIVERY NOTE", no="No.", date="dated", dest="Consignee", cons="Delivery address",
               hdr=["Item", "REF", "Description", "Lot", "Expiry", "Qty", "Unit"], caus="Terms of delivery: DAP Granarolo (Incoterms 2020)",
               vet="Carrier: EuroMed Freight Ltd", colli="Packages", peso="Weight kg", ord="Your order"),
}


def supplier_page(cid):
    c = CAR[cid]
    s = c["fornitore"]
    lang = MFR_LANG[s]
    L = _SL[lang]
    St = _St(8)
    col, name, addr = SUP_LH[s]
    fmt = {"it": d_it, "de": d_de, "en": d_it}[lang]
    hdr = Table([[D.P(f"<font color='{col}' size='14'><b>{name}</b></font>", "n", St, markup=True), D.P(L["t"], "h2", St)],
                 [D.P(addr, "s", St), D.P(f"{L['no']} {c['ddt_fornitore'].replace('DDT ', '')}  {L['date']} {fmt(c['data_ddt_fornitore'])}", "b", St)]],
                colWidths=[110 * mm, 64 * mm])
    hdr.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    r = R("supddt", cid)
    po = f"OA26/{r.randint(300, 699):04d}"
    dest = D.table([[L["dest"], L["cons"]],
                    [f"{RAGIONE}\n{SEDE_TXT}\nP.IVA IT{PIVA}", f"{RAGIONE}\nMagazzino\n{MAG_TXT}"]],
                   [87 * mm, 87 * mm], font_size=7.8, S=St)
    rows = [L["hdr"]]
    tot = 0
    for k, l in enumerate(CARL[cid], 1):
        a = ART[l["articolo"]]
        lot = LOT[l["lotto"]]
        q = int(l["qta_ddt_fornitore"])
        tot += q
        rows.append([str(k * 10), a["ref"], item_name(l["articolo"], lang), l["lotto"], fmt(lot["scadenza"]), D.num(q, 0),
                     {"it": "PZ", "de": "Stk", "en": "pcs"}[lang] if a["um"] == "PZ" else {"it": "CF", "de": "Pkg", "en": "box"}[lang]])
    lines = D.table(rows, [10 * mm, 26 * mm, 74 * mm, 24 * mm, 18 * mm, 14 * mm, 9 * mm], right=(5,), font_size=7.6, S=St)
    colli = max(1, tot // max(1, int(ART[CARL[cid][0]["articolo"]]["confezione"]) * 8))
    foot = D.table([[L["ord"], po, L["colli"], str(colli), L["peso"], D.num(colli * r.uniform(3, 9), 1)],
                    [L["caus"], "", L["vet"], "", "", ""]], [26 * mm, 30 * mm, 24 * mm, 40 * mm, 22 * mm, 32 * mm],
                   header=False, font_size=7.4, S=St, span=[((0, 1), (1, 1)), ((2, 1), (5, 1))])
    who = TEAM["magazzino"][0] if r.random() < 0.7 else "Davide Bruno"
    initials = "".join(x[0] for x in who.split())
    stamp = Table([[D.Stamp(["RICEVUTO", f"il {d_it(c['data'])}", "Medivalle - Granarolo"], seed=("rx", cid), w=48 * mm, h_=17 * mm,
                            color="#7A1B1B"),
                    D.Signature(("rxsig", cid), w=24 * mm, h_=10 * mm), D.P(f"{initials}  colli ok", "n", St)]],
                  colWidths=[55 * mm, 30 * mm, 40 * mm])
    return [hdr, Spacer(1, 3 * mm), dest, Spacer(1, 3 * mm), lines, Spacer(1, 3 * mm), foot, Spacer(1, 8 * mm), stamp]


def month_scan(y, m, path):
    cids = sorted([c for c in CAR if c and CAR[c]["data"][:7] == f"{y}-{m:02d}"], key=lambda c: (CAR[c]["data"], c))
    if not cids:
        return []
    story = []
    for i, cid in enumerate(cids):
        if i:
            story.append(PageBreak())
        story += supplier_page(cid)
    last = max(dd(CAR[c]["data"]) for c in cids)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "clean.pdf")
        D.build_pdf(p, story, margins=(18, 18, 16, 18), note=D.SYNTH_NOTE)
        D.scan(p, path, ("supscan", y, m), when=dt.datetime(last.year, last.month, last.day, 17, 30), dpi=100)
    return cids


def run():
    base = out(SRV, *LOG)
    n = 0
    dids = sorted(DDT, key=lambda x: int(DDT[x]["numero"]))
    if sample():
        signed = [x for x in dids if ddt_filename(x)[1]][:1]
        hosp = [x for x in dids if ORD[DDT[x]["ordine"]]["canale"] == "NSO"][:1]
        priv = [x for x in dids if ORD[DDT[x]["ordine"]]["canale"] != "NSO" and not ddt_filename(x)[1]][:1]
        dids = hosp + priv + signed
    for did in dids:
        d = DDT[did]
        name, signed = ddt_filename(did)
        p = os.path.join(base, "DDT emessi", d["data"][:7], name)
        if signed:
            D.ensure_dir(p)
            arr = dd(d["data"]) + dt.timedelta(days=2)
            D.scan_story(p, ddt_story(did, signed=True), seed=("ddtscan", did), when=dt.datetime(arr.year, arr.month, arr.day, 10, 12),
                         **{k: v for k, v in _ddt_kw(did).items() if k in ("on_page", "margins", "page_numbers")})
        else:
            D.write_bytes(p, ddt_pdf_bytes(did))
        REG.add("logistica", p, tipo="ddt_firmato_scansione" if signed else "ddt", riferimento=did, data=d["data"],
                cliente=d["cliente"], lingua="it", scansionato=signed)
        n += 1
    months = sorted({CAR[c]["data"][:7] for c in CAR})
    if sample():
        months = months[:1]
    for ym in months:
        y, m = int(ym[:4]), int(ym[5:])
        p = os.path.join(base, "DDT fornitori (scansioni)", f"Scansione DDT ingresso {MESI[m - 1]} {y}.pdf")
        cids = month_scan(y, m, p)
        REG.add("logistica", p, tipo="scansione_ddt_fornitori", riferimento="|".join(cids), data=f"{ym}", cliente="",
                lingua="it|de|en", scansionato=True, pagine=len(cids))
        n += 1
    return n
