"""SAP Business One table exports (CSV, ';', German decimals), named after the SAP tables."""
from collections import defaultdict
from decimal import Decimal

from .base import (IDX, V, out, write_csv_de, de, pd, dec, q2, Q4, sap_price, supplier_ls, person, KV, hnum,
                   cust, TODAY)

SEP = ";"


def n(x, d=2):
    """SAP export number: no thousands separator, comma decimals."""
    if x in (None, ""):
        return ""
    return de(Decimal(str(x)), d).replace(".", "")


def d8(s):
    """SAP export date: YYYYMMDD as B1's CSV export writes it."""
    if not s:
        return ""
    return s.replace("-", "") if isinstance(s, str) else s.strftime("%Y%m%d")


VAT_OUT = {"Inland 19 %": ("A19", Decimal("19")), "innergemeinschaftliche Lieferung": ("AEU0", Decimal("0")),
           "Ausfuhrlieferung": ("AEX0", Decimal("0"))}
GROUPS_C = {"DE": (100, "Kunden Inland"), "AT": (101, "Kunden EU"), "CZ": (101, "Kunden EU"), "CH": (102, "Kunden Drittland")}
GROUPS_S = {"rohmaterial": (110, "Lieferanten Rohmaterial"), "prozesse": (111, "Lieferanten Fremdbearbeitung"),
            "werkzeuge": (112, "Lieferanten Werkzeuge/Betriebsstoffe"), "instandhaltung": (113, "Lieferanten Instandhaltung"),
            "logistik": (114, "Lieferanten Logistik"), "dienstleistung": (115, "Lieferanten Dienstleistungen")}
PAY_TERMS = {}


def pay_code(text):
    if text not in PAY_TERMS:
        PAY_TERMS[text] = len(PAY_TERMS) + 1
    return PAY_TERMS[text]


def slp(key):
    return person(key)["name"] if key else "- Kein Vertriebsmitarbeiter -"


def buyer(s, po, day):
    """Who placed the order: Thomas Becker for material and outside processing, otherwise someone in his team."""
    if s["gruppe"] in ("rohmaterial", "prozesse"):
        return person("kv05")["name"]
    team = [e for e in V.empleados if e["abteilung"] == "Einkauf" and not e["org_id"]
            and e["eintritt"] <= day and (not e["austritt"] or e["austritt"] >= day)]
    return team[hnum("buyer", po, mod=len(team))]["name"] if team else person("kv05")["name"]


def purchase_item_code(text, einheit):
    """Stable item codes for purchased materials and consumables; services stay without item code."""
    if einheit in ("kg",) or any(k in text for k in ("Wendeschneidplatte", "Spannzange", "Bohrer", "Gewinde",
                                                      "Hydrauliköl", "Schutzhandschuhe", "Schleifscheibe",
                                                      "Normteile", "Reinigungsmittel", "Fräser", "Messschieber")):
        pre = "RM" if einheit == "kg" else "HB"
        return f"{pre}-{hnum('pitem', text, mod=90000) + 10000}"
    return ""


def export_all():
    X = IDX()
    counts = {}
    W = lambda name, hdr, rows: counts.__setitem__(name, write_csv_de(out("sap", name + ".csv"), hdr, rows))

    # ------------------------------------------------ OCRD business partners
    hdr = ["CardCode", "CardName", "CardType", "GroupCode", "GroupName", "CardFName", "Address", "ZipCode", "City",
           "Country", "LicTradNum", "VatStatus", "Phone1", "E_Mail", "IntrntSite", "GroupNum", "PymntGroup",
           "Currency", "SlpName", "DflIBAN", "frozenFor", "frozenFrom", "CreateDate", "UpdateDate"]
    rows = []
    for c in V.clientes:
        g = GROUPS_C[c["land"]]
        frozen = "Y" if c["aktiv_bis"] else "N"
        vat = "Y" if c["steuer"] == "Inland 19 %" else ("E" if c["land"] in ("AT", "CZ") else "N")
        create = c["aktiv_ab"] or f"20{10 + hnum('crd', c['code'], mod=14):02d}-{1 + hnum('crm', c['code'], mod=12):02d}-{1 + hnum('crdd', c['code'], mod=27):02d}"
        lic = c["ust_id"]
        if c["code"] == "C10":
            lic = c["ust_id"]  # maintained after the July 2025 invoice error
        rows.append([c["sap_code"], c["name"], "C", g[0], g[1], c["kurzname"], c["strasse"], c["plz"], c["ort"],
                     c["land"], lic, vat, "", f"rechnung@{c['domain']}" if hnum('em', c['code'], mod=3) else "",
                     c["domain"], pay_code(c["zahlungsbedingung"]), c["zahlungsbedingung"], "EUR",
                     slp(c["key_account"]), "", frozen, d8(c["aktiv_bis"]), d8(create),
                     d8(c["aktiv_bis"] or "2026-11-28")])
    for s in V.proveedores:
        g = GROUPS_S[s["gruppe"]]
        iban = s["iban"]
        if s["code"] == "S061":
            iban = [x for x in V.cambios_bancarios if x["lieferant"] == "S061"][0]["iban_neu"]
        terms = f"{s['zahlungsziel_tage']} Tage netto" + (", 14 Tage 2 % Skonto" if s["skonto_2pct_14_tage"] == "true" else "")
        if s["lastschrift"] == "true":
            terms = "SEPA-Lastschrift"
        rows.append([s["sap_code"], s["name"], "S", g[0], g[1], "", "", s["plz"], s["ort"], s["land"], s["ust_id"],
                     "Y" if s["land"] == "DE" else "E", "", "", s["domain"], pay_code(terms), terms, "EUR", "",
                     iban.replace(" ", ""), "N", "",
                     f"20{12 + hnum('crs', s['code'], mod=12):02d}{1 + hnum('crsm', s['code'], mod=12):02d}{1 + hnum('crsd', s['code'], mod=27):02d}",
                     "20261008" if s["code"] == "S061" else "20250102"])
    W("OCRD", hdr, rows)

    # ------------------------------------------------ OITM items
    hdr = ["ItemCode", "ItemName", "ItmsGrpCod", "ItmsGrpNam", "InvntryUom", "SalUnitMsr", "SWeight1", "SWW",
           "U_Werkstoff", "U_Kunde", "U_KdTeileNr", "U_ZeichnIdx", "AvgPrice", "validFor", "CreateDate"]
    fam = {"SG": (101, "Sensorgehäuse"), "VG": (102, "Ventilgehäuse"), "WB": (103, "Wellen und Bolzen"),
           "MT": (104, "Medizintechnik"), "MS": (105, "Messingteile")}
    rows = []
    for a in V.articulos:
        g = fam[a["familie"]]
        rows.append([a["artikel"], a["bezeichnung"], g[0], g[1], "Stk", "Stk", n(a["gewicht_kg"], 3), "",
                     a["werkstoff"], cust(a["kunde"])["sap_code"], a["kunden_teilenr"], a["zeichnungsrevision"],
                     n(a["herstellkosten"], 4), "Y", d8(a["serienstart"] or "2019-01-15")])
    for code, name in (("MTZ-ST", "Materialteuerungszuschlag Stahl"), ("MTZ-ES", "Materialteuerungszuschlag Edelstahl"),
                       ("BONUS", "Jahresbonus"), ("GU-DIV", "Gutschrift diverse")):
        rows.append([code, name, 199, "Dienstleistungen/Zuschläge", "kg" if code.startswith("MTZ") else "Stk",
                     "kg" if code.startswith("MTZ") else "Stk", "", "", "", "", "", "", "", "Y", "20190115"])
    W("OITM", hdr, rows)

    # ------------------------------------------------ OSPP / SPP1 / SPP2 special prices (SAP view)
    sap_rows = [r for r in V.precios if r["quelle"].startswith("SAP")]
    per = defaultdict(list)
    for r in sap_rows:
        per[(r["kunde"], r["artikel"])].append(r)
    ospp, spp1, spp2 = [], [], []
    for (k, a), lst in per.items():
        lst.sort(key=lambda r: r["gueltig_ab"])
        cc = cust(k)["sap_code"]
        cur = [r for r in lst if r["gueltig_ab"] <= TODAY.isoformat()][-1]
        ospp.append([a, cc, n(cur["grundpreis"], 4), "EUR", "0", "Y", "N", "Y" if len(lst) > 1 else "N"])
        for i, r in enumerate(lst):
            to = ""
            if i + 1 < len(lst):
                to = (pd(lst[i + 1]["gueltig_ab"]).toordinal() - 1)
                import datetime as _dt
                to = _dt.date.fromordinal(to).strftime("%Y%m%d")
            spp1.append([a, cc, i, n(r["grundpreis"], 4), "EUR", "0", d8(r["gueltig_ab"]), to])
            if r["staffel"]:
                base = dec(r["grundpreis"])
                for j, (amt, f) in enumerate(((1, Decimal("1.12")), (500, Decimal("1.06")), (1000, Decimal("1")))):
                    spp2.append([a, cc, i, j, amt, n((base * f).quantize(Q4), 4), "EUR"])
    W("OSPP", ["ItemCode", "CardCode", "Price", "Currency", "Discount", "Valid", "Expand", "AutoUpdt"], ospp)
    W("SPP1", ["ItemCode", "CardCode", "LINENUM", "Price", "Currency", "Discount", "FromDate", "ToDate"], spp1)
    W("SPP2", ["ItemCode", "CardCode", "SPP1LNum", "SPP2LNum", "Amount", "Price", "Currency"], spp2)

    # ------------------------------------------------ sales: price lookup via delivered/invoiced lines
    inv_price = {}
    for l in V.facturas_venta_lineas:
        if l["art"] == "RE" and l["lieferschein"] and l["artikel"]:
            inv_price[(l["lieferschein"], l["artikel"])] = dec(l["einzelpreis"])
    ls_of_order_line = defaultdict(list)
    for l in V.entregas_lineas:
        ls_of_order_line[(l["auftrag"], l["auftrag_pos"])].append(l)

    # ------------------------------------------------ ORDR / RDR1
    orders = sorted(V.pedidos_venta, key=lambda r: r["auftrag"])
    entry = {o["auftrag"]: i + 1 for i, o in enumerate(orders)}
    hdr_o = ["DocEntry", "DocNum", "DocType", "CANCELED", "DocStatus", "DocDate", "DocDueDate", "TaxDate", "CardCode",
             "CardName", "NumAtCard", "DocTotal", "VatSum", "DocCur", "SlpName", "Comments", "U_Auftragsart"]
    hdr_l = ["DocEntry", "LineNum", "ItemCode", "Dscription", "SubCatNum", "Quantity", "OpenQty", "Price", "LineTotal",
             "VatGroup", "LineStatus", "ShipDate", "U_ZeichnIdx"]
    ro, rl = [], []
    for o in orders:
        c = cust(o["kunde"])
        vg, rate = VAT_OUT[c["steuer"]]
        lines = X["pvl"][o["auftrag"]]
        d0 = pd(o["datum"])
        due = d0.replace(day=1) if o["typ"] == "Lieferabruf" else d0
        import datetime as _dt
        if o["typ"] == "Lieferabruf":
            due = (d0.replace(day=28) + _dt.timedelta(days=4)).replace(day=1) if d0.day > 20 else d0.replace(day=min(d0.day + 5, 28))
        else:
            due = d0 + _dt.timedelta(days=21 + hnum("due", o["auftrag"], mod=21))
        tot = Decimal(0)
        open_any = False
        for i, l in enumerate(lines):
            dl = ls_of_order_line.get((o["auftrag"], l["pos"]), [])
            price = None
            for x in dl:
                price = inv_price.get((x["lieferschein"], l["artikel"]))
                if price is not None:
                    break
            if o["typ"] == "Kostenlose Ersatzlieferung":
                price = Decimal(0)
            if price is None:
                price = sap_price(o["kunde"], l["artikel"], d0, Decimal(l["menge"]))
            lt = q2(Decimal(l["menge"]) * price)
            tot += lt
            openq = Decimal(l["menge"]) - Decimal(l["geliefert"] or 0)
            st = "C" if openq <= 0 or l["status"] in ("geliefert", "storniert") else "O"
            open_any |= st == "O"
            a = X["art"].get(l["artikel"], {})
            rl.append([entry[o["auftrag"]], i, l["artikel"], a.get("bezeichnung", ""), l["kunden_teilenr"],
                       n(l["menge"], 0), n(max(openq, 0), 0), n(price, 4), n(lt), vg, st, d8(due),
                       a.get("zeichnungsrevision", "")])
        vat = q2(tot * rate / 100)
        com = {"Lieferabruf": f"Lieferabruf {o['kunden_bestellnr']}", "Musterbestellung": f"Muster lt. Angebot {o['angebot']}".strip(),
               "Kostenlose Ersatzlieferung": "Kostenlose Ersatzlieferung (Reklamation)", "Bestellung": ""}[o["typ"]]
        if o["angebot"] and o["typ"] == "Bestellung":
            com = f"Basierend auf Angebot {o['angebot']}"
        ro.append([entry[o["auftrag"]], o["auftrag"], "I", "N", "O" if open_any else "C", d8(o["datum"]), d8(due),
                   d8(o["datum"]), c["sap_code"], c["name"], o["kunden_bestellnr"], n(tot + vat), n(vat), "EUR",
                   slp(c["key_account"]), com, o["typ"]])
    W("ORDR", hdr_o, ro)
    W("RDR1", hdr_l, rl)

    # ------------------------------------------------ ODLN / DLN1
    dels = sorted(V.entregas, key=lambda r: r["lieferschein"])
    dentry = {d["lieferschein"]: i + 1 for i, d in enumerate(dels)}
    ro, rl = [], []
    for d in dels:
        c = cust(d["kunde"])
        vg, rate = VAT_OUT[c["steuer"]]
        tot = Decimal(0)
        lines = X["enl"][d["lieferschein"]]
        first_order = X["pv"].get(d["auftraege"].split("|")[0], {})
        for i, l in enumerate(lines):
            p = Decimal(0) if d["kostenlos"] == "true" else inv_price.get((d["lieferschein"], l["artikel"]))
            if p is None:
                p = sap_price(d["kunde"], l["artikel"], pd(d["datum"]), Decimal(l["menge"]))
            lt = q2(Decimal(l["menge"]) * p)
            tot += lt
            a = X["art"].get(l["artikel"], {})
            rl.append([dentry[d["lieferschein"]], i, l["artikel"], a.get("bezeichnung", ""), l["kunden_teilenr"],
                       n(l["menge"], 0), n(p, 4), n(lt), vg, 17, entry.get(l["auftrag"], ""), int(l["auftrag_pos"]) - 1,
                       l["revision"]])
        vat = q2(tot * rate / 100)
        invd = d["lieferschein"] in X["inv_of_ls"] or d["kostenlos"] == "true"
        ro.append([dentry[d["lieferschein"]], d["lieferschein"], "N", "C" if invd else "O", d8(d["datum"]),
                   c["sap_code"], c["name"], first_order.get("kunden_bestellnr", ""), n(tot + vat), n(vat), "EUR",
                   n(d["gewicht_kg"], 3), d["spediteur"], "Y" if d["kostenlos"] == "true" else "N"])
    W("ODLN", ["DocEntry", "DocNum", "CANCELED", "DocStatus", "DocDate", "CardCode", "CardName", "NumAtCard",
               "DocTotal", "VatSum", "DocCur", "U_Gewicht_kg", "U_Spediteur", "U_Kostenlos"], ro)
    W("DLN1", ["DocEntry", "LineNum", "ItemCode", "Dscription", "SubCatNum", "Quantity", "Price", "LineTotal",
               "VatGroup", "BaseType", "BaseEntry", "BaseLine", "U_ZeichnIdx"], rl)

    # ------------------------------------------------ OINV / INV1 and ORIN / RIN1
    inv = sorted([f for f in V.facturas_venta if f["art"] == "RE"], key=lambda r: r["beleg"])
    cn = sorted([f for f in V.facturas_venta if f["art"] == "GU"], key=lambda r: r["beleg"])
    ientry = {f["beleg"]: i + 1 for i, f in enumerate(inv)}
    centry = {f["beleg"]: i + 1 for i, f in enumerate(cn)}
    hdr_h = ["DocEntry", "DocNum", "DocType", "CANCELED", "DocStatus", "DocDate", "DocDueDate", "TaxDate", "CardCode",
             "CardName", "NumAtCard", "DocTotal", "VatSum", "PaidToDate", "DocCur", "PymntGroup", "SlpName",
             "Comments", "U_Versandformat"]
    hdr_l = ["DocEntry", "LineNum", "ItemCode", "Dscription", "SubCatNum", "Quantity", "unitMsr", "Price",
             "LineTotal", "VatGroup", "VatPrcnt", "BaseType", "BaseEntry", "BaseLine"]
    for docs_, ent, hname, lname in ((inv, ientry, "OINV", "INV1"), (cn, centry, "ORIN", "RIN1")):
        rh, rl = [], []
        for f in docs_:
            c = cust(f["kunde"])
            vg, rate = VAT_OUT[c["steuer"]]
            if f["ust_satz"] == "0.19":
                vg, rate = "A19", Decimal(19)
            closed = f["status"] in ("bezahlt", "verrechnet", "storniert", "mit stornierter Rechnung verrechnet")
            paid = dec(f["bezahlt"]) + dec(f["skonto"])
            if f["status"] == "storniert":
                paid = dec(f["brutto"])
            if f["art"] == "RE":
                com = f"Basierend auf Lieferungen {', '.join(f['lieferscheine'].split('|'))}." if f["lieferscheine"] else ""
                if f["status"] == "storniert":
                    com += " Storniert mit Gutschrift 2540012."
            else:
                com = f"{f['grund']}. Bezug Rechnung {f['bezug']}." if f["bezug"] else f"{f['grund']}."
            rh.append([ent[f["beleg"]], f["beleg"], "I", "N", "C" if closed else "O", d8(f["datum"]),
                       d8(f["faellig"]), d8(f["datum"]), c["sap_code"], c["name"], f["kunden_bestellnr"],
                       n(f["brutto"]), n(f["ust"]), n(paid if f["art"] == "RE" else dec(f["brutto"])), "EUR",
                       c["zahlungsbedingung"], slp(c["key_account"]), com,
                       "ZUGFeRD 2.3" if f["format"].startswith("ZUGFeRD") else "PDF per E-Mail"])
            for i, l in enumerate(X["fvl"][f["beleg"]]):
                if l["zeilenart"] == "mtz":
                    code = "MTZ-ES" if "Edelstahl" in l["text"] else "MTZ-ST"
                    unit = "kg"
                elif l["zeilenart"] == "bonus":
                    code, unit = "BONUS", "Stk"
                else:
                    code, unit = l["artikel"] or "GU-DIV", "Stk"
                bt, be, bl = -1, "", ""
                if f["art"] == "RE" and l["lieferschein"]:
                    bt, be = 15, dentry.get(l["lieferschein"], "")
                    for k, dl in enumerate(X["enl"].get(l["lieferschein"], [])):
                        if dl["artikel"] == l["artikel"]:
                            bl = k
                            break
                elif f["art"] == "GU" and f["bezug"] in ientry and l["zeilenart"] in ("gutschrift", "storno"):
                    bt, be = 13, ientry[f["bezug"]]
                rl.append([ent[f["beleg"]], i, code, l["text"], l["kunden_teilenr"],
                           n(l["menge"], 3 if unit == "kg" else 0), unit, n(l["einzelpreis"], 4), n(l["betrag"]), vg,
                           n(rate, 0), bt, be, bl])
        W(hname, hdr_h, rh)
        W(lname, hdr_l, rl)

    # ------------------------------------------------ OPOR / POR1
    pos_ = sorted(X["pc"].items())
    pentry = {k: i + 1 for i, (k, _) in enumerate(pos_)}
    prov = X["prov"]
    ro, rl = [], []
    for k, lines in pos_:
        s = prov[lines[0]["lieferant"]]
        tot = Decimal(0)
        open_any = False
        service = all(not purchase_item_code(l["text"], l["einheit"]) for l in lines)
        for i, l in enumerate(lines):
            lt = q2(dec(l["menge"]) * dec(l["preis"]))
            tot += lt
            openq = dec(l["menge"]) - dec(l["erhalten"])
            st = "O" if openq > 0 else "C"
            open_any |= st == "O"
            rl.append([pentry[k], int(l["pos"]) - 1, purchase_item_code(l["text"], l["einheit"]), l["text"],
                       n(l["menge"], 3 if l["einheit"] == "kg" else 0), l["einheit"],
                       n(max(openq, Decimal(0)), 3 if l["einheit"] == "kg" else 0), n(l["preis"], 4), n(lt),
                       "V19" if s["land"] == "DE" else "VEU0", st])
        rate = Decimal(19) if s["land"] == "DE" else Decimal(0)
        vat = q2(tot * rate / 100)
        ro.append([pentry[k], k, "S" if service else "I", "N", "O" if open_any else "C", d8(lines[0]["datum"]),
                   s["sap_code"], s["name"], n(tot + vat), n(vat), "EUR", buyer(s, k, lines[0]["datum"])])
    W("OPOR", ["DocEntry", "DocNum", "DocType", "CANCELED", "DocStatus", "DocDate", "CardCode", "CardName",
               "DocTotal", "VatSum", "DocCur", "U_Besteller"], ro)
    W("POR1", ["DocEntry", "LineNum", "ItemCode", "Dscription", "Quantity", "unitMsr", "OpenQty", "Price",
               "LineTotal", "VatGroup", "LineStatus"], rl)

    # ------------------------------------------------ OPDN / PDN1
    po_line = {(l["bestellung"], l["pos"]): l for k, ls in X["pc"].items() for l in ls}
    gr = sorted(X["rc"].items())
    gentry = {k: i + 1 for i, (k, _) in enumerate(gr)}
    ro, rl = [], []
    for k, lines in gr:
        s = prov[lines[0]["lieferant"]]
        tot = Decimal(0)
        for i, l in enumerate(lines):
            pl = po_line[(l["bestellung"], l["pos"])]
            lt = q2(dec(l["menge"]) * dec(pl["preis"]))
            tot += lt
            rl.append([gentry[k], i, purchase_item_code(l["text"], l["einheit"]), l["text"],
                       n(l["menge"], 3 if l["einheit"] == "kg" else 0), l["einheit"], n(pl["preis"], 4), n(lt),
                       22, pentry[l["bestellung"]], int(l["pos"]) - 1])
        rate = Decimal(19) if s["land"] == "DE" else Decimal(0)
        vat = q2(tot * rate / 100)
        ro.append([gentry[k], k, "N", "C", d8(lines[0]["datum"]), s["sap_code"], s["name"],
                   supplier_ls(s["code"], k), n(tot + vat), n(vat), "EUR"])
    W("OPDN", ["DocEntry", "DocNum", "CANCELED", "DocStatus", "DocDate", "CardCode", "CardName", "NumAtCard",
               "DocTotal", "VatSum", "DocCur"], ro)
    W("PDN1", ["DocEntry", "LineNum", "ItemCode", "Dscription", "Quantity", "unitMsr", "Price", "LineTotal",
               "BaseType", "BaseEntry", "BaseLine"], rl)

    # ------------------------------------------------ OPCH / PCH1 (posted A/P invoices) and ORPC / RPC1 (self-billing credits)
    posted = [f for f in V.facturas_compra if f["gebucht_am"]]
    inv_p = sorted([f for f in posted if not f["typ"].startswith("Gutschrift")], key=lambda r: r["sap_beleg"])
    crd_p = sorted([f for f in posted if f["typ"].startswith("Gutschrift")], key=lambda r: r["sap_beleg"])
    gr_line = defaultdict(list)
    for k, ls in X["rc"].items():
        for i, l in enumerate(ls):
            gr_line[k].append((i, l))
    for rows_, hname, lname, base_nm in ((inv_p, "OPCH", "PCH1", 20), (crd_p, "ORPC", "RPC1", -1)):
        rh, rl = [], []
        for e_, f in enumerate(rows_, 1):
            s = prov[f["lieferant"]]
            vg = "V19" if f["ust_satz"] == "0.19" else ("V13B" if "13b" in f["hinweis"] else "VEU0" if "innergem" in f["hinweis"] else "V0")
            paid = dec(f["zahlbetrag"]) + dec(f["skonto_gezogen"])
            com = f["typ"]
            if f["korrektur_von"]:
                com += f" zu {X['fc'][f['korrektur_von']]['lieferant_re_nr']}"
            rh.append([e_, f["sap_beleg"], "N", "C" if f["bezahlt_am"] else "O", d8(f["gebucht_am"]), d8(f["faellig"]),
                       d8(f["datum"]), s["sap_code"], s["name"], f["lieferant_re_nr"], n(f["brutto"]), n(f["ust"]),
                       n(paid), "EUR", com, f["format"], f["eingang"].replace("-", "")])
            for i, l in enumerate(X["fcl"][f["sap_beleg"]]):
                bt, be, bl = -1, "", ""
                if l["wareneingang"] and l["wareneingang"] in gentry:
                    bt, be = 20, gentry[l["wareneingang"]]
                    for j, g in gr_line[l["wareneingang"]]:
                        if g["text"] == l["text"]:
                            bl = j
                            break
                elif l["bestellung"] and l["bestellung"] in pentry:
                    bt, be = 22, pentry[l["bestellung"]]
                rl.append([e_, i, purchase_item_code(l["text"], l["einheit"]), l["text"],
                           n(l["menge"], 3 if l["einheit"] == "kg" else 0), l["einheit"], n(l["preis"], 4),
                           n(l["betrag"]), vg, bt, be, bl])
        W(hname, ["DocEntry", "DocNum", "CANCELED", "DocStatus", "DocDate", "DocDueDate", "TaxDate", "CardCode",
                  "CardName", "NumAtCard", "DocTotal", "VatSum", "PaidToDate", "DocCur", "Comments",
                  "U_Eingangsformat", "U_Eingangsdatum"], rh)
        W(lname, ["DocEntry", "LineNum", "ItemCode", "Dscription", "Quantity", "unitMsr", "Price", "LineTotal",
                  "VatGroup", "BaseType", "BaseEntry", "BaseLine"], rl)

    # payment terms lookup table (OCTG) so GroupNum resolves
    W("OCTG", ["GroupNum", "PymntGroup"], [[v, k] for k, v in sorted(PAY_TERMS.items(), key=lambda x: x[1])])
    return counts
