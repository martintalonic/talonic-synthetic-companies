"""Recompute the answers of _CONTROL/preguntas_y_respuestas.md from the ground truth and check that the document
quotes them. Run from EMPRESAS:  python3 _COMUN/generadores/kv02/respuestas.py  (exit code 1 if something is off)."""
import json
import os
import re
import sys
from collections import defaultdict
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kv02.base import V, IDX, CO, dec, pd, D, docs  # noqa: E402

Z = Decimal(0)


def de(x):
    return docs.num(x, 2)


def answers():
    A = {}
    fv, fvl = V.facturas_venta, V.facturas_venta_lineas
    cli = IDX()["cli"]
    # P01 sample question
    dif = V.diferencias_precio_contrato
    hess = sum((dec(r["differenz"]) for r in dif if r["kunde"] == "C2" and r["datum"][:4] == "2025"), Z)
    rh25 = sum((dec(r["differenz"]) for r in dif if r["kunde"] == "C3" and r["datum"][:4] == "2025"), Z)
    A["P01"] = {"Hessler": de(hess), "Rheintal": de(rh25), "total": de(hess + rh25),
                "hessler_lieferungen": [min(r["lieferdatum"] for r in dif if r["kunde"] == "C2"),
                                        max(r["lieferdatum"] for r in dif if r["kunde"] == "C2")],
                "rechnungen_hessler": sorted({r["rechnung"] for r in dif if r["kunde"] == "C2"}),
                "rechnungen_rheintal_2025": sorted({r["rechnung"] for r in dif if r["kunde"] == "C3" and r["datum"][:4] == "2025"})}
    # P02 Rheintal MTZ whole period
    rh = [r for r in dif if r["kunde"] == "C3"]
    A["P02"] = {"total": de(sum((dec(r["differenz"]) for r in rh), Z)), "rechnungen": len({r["rechnung"] for r in rh}),
                "erste": min(r["datum"] for r in rh), "letzte": max(r["datum"] for r in rh),
                "2026": de(sum((dec(r["differenz"]) for r in rh if r["datum"][:4] == "2026"), Z))}
    # P03 Hessler credit note refund at old price
    gu = [f for f in fv if f["art"] == "GU" and f["grund"] == "Reklamation 8D-2025-007"][0]
    # the 1,840 scrapped parts were credited at the invoiced (pre-amendment) price instead of the contract price
    gl = [l for l in fvl if l["beleg"] == gu["beleg"]][0]
    c8d = [r for r in V.reclamaciones_8d if r["nr"] == "8D-2025-007"][0]
    ldate = IDX()["en"][c8d["lieferschein"]]["datum"]
    cp = [p for p in V.precios if p["quelle"] == "Vertrag" and p["kunde"] == "C2" and p["artikel"] == gl["artikel"]
          and p["gueltig_ab"] <= ldate]
    cp = dec(sorted(cp, key=lambda p: p["gueltig_ab"])[-1]["grundpreis"])
    refund = ((dec(gl["einzelpreis"]) - cp) * dec(gl["menge"])).quantize(Decimal("0.01"))
    A["P03"] = {"gutschrift": gu["beleg"], "datum": gu["datum"], "netto": de(dec(gu["netto"])), "zu_viel_erstattet": de(refund),
                "netto_ueberberechnet_hessler": de(hess - refund)}
    # P04 revenue 2025
    rev = defaultdict(Decimal)
    for f in fv:
        if f["datum"][:4] == "2025":
            rev[f["kunde"]] += dec(f["netto"]) * (1 if f["art"] == "RE" else -1)
    top = sorted(rev.items(), key=lambda x: -x[1])[:3]
    A["P04"] = {"umsatz_2025": de(sum(rev.values(), Z)), "top3": [(k, cli[k]["name"], de(v)) for k, v in top]}
    # P05 DATEV accounts
    A["P05"] = [(c["code"], c["name"], c["sap_code"], c["datev_konto"]) for c in V.clientes if c["datev_abweichend"] == "true"]
    # P06 supplier mismatches November 2026
    fc = V.facturas_compra
    prov = IDX()["prov"]
    nov = [f for f in fc if f["eingang"][:7] == "2026-11" and f["abweichung"] in ("menge", "preis", "ohne_bestellnr")]
    A["P06"] = [(f["sap_beleg"], prov[f["lieferant"]]["name"], f["lieferant_re_nr"], f["abweichung"], f["status"]) for f in
                sorted(nov, key=lambda f: f["sap_beleg"])]
    # P07 paid twice
    dup = [f for f in fc if f["duplikat_von"] and f["bezahlt_am"]]
    A["P07"] = [(f["lieferant_re_nr"], prov[f["lieferant"]]["name"], de(dec(f["brutto"])), IDX()["fc"][f["duplikat_von"]]["bezahlt_am"],
                 f["bezahlt_am"]) for f in dup]
    # P08 overpaid unnoticed
    over = [f for f in fc if dec(f["ueberbetrag"]) > 0 and f["bezahlt_am"]]
    A["P08"] = {"anzahl": len(over), "summe": de(sum((dec(f["ueberbetrag"]) for f in over), Z)),
                "liste": [(f["sap_beleg"], prov[f["lieferant"]]["name"], f["lieferant_re_nr"], f["abweichung"], de(dec(f["ueberbetrag"])))
                          for f in sorted(over, key=lambda f: f["sap_beleg"])]}
    # P09 lost discounts
    lost = [f for f in fc if dec(f["skonto_verloren"]) > 0]
    A["P09"] = {"anzahl": len(lost), "summe": de(sum((dec(f["skonto_verloren"]) for f in lost), Z))}
    # P10 Kornmayer
    kor = [f for f in fv if f["kunde"] == "C6" and f["art"] == "RE" and dec(f["offen"]) > 0]
    pays = [z for z in V.cobros if z["kunde"] == "C6"]
    dels = [e for e in V.entregas if e["kunde"] == "C6"]
    A["P10"] = {"offen_brutto": de(sum((dec(f["offen"]) for f in kor), Z)), "rechnungen": sorted(f["beleg"] for f in kor),
                "erste": min(f["datum"] for f in kor), "letzte_zahlung": max(z["datum"] for z in pays),
                "letzte_lieferung": max(e["datum"] for e in dels)}
    # P11 ISO 13485 gap
    gap = [e for e in V.entregas if "2026-03-14" <= e["datum"] <= "2026-04-21" and cli[e["kunde"]]["branche"] == "medical"
           and e["kostenlos"] == "false"]
    A["P11"] = {"vellmar": sorted((e["lieferschein"], e["datum"]) for e in gap if e["kunde"] == "C4"), "alle_medizin": len(gap)}
    # P12 bank details
    A["P12"] = [(c["datum"], prov[c["lieferant"]]["name"], c["absender"], c["ergebnis"], c["iban_neu"], c["geaendert_am"])
                for c in V.cambios_bancarios]
    # P13 Hessler open items now (persona C)
    op = [l for l in V.pedidos_venta_lineas if IDX()["pv"][l["auftrag"]]["kunde"] == "C2" and l["status"] in ("offen", "teilgeliefert")]
    inv = [(f["beleg"], f["datum"], de(dec(f["brutto"])), f["faellig"]) for f in fv if f["kunde"] == "C2" and f["status"] in ("offen", "überfällig")]
    c8d = [r["nr"] for r in V.reclamaciones_8d if r["kunde"] == "C2"]
    ctr = [(c["vertrag_nr"], c["gueltig_bis"], c["inhalt"]) for c in V.contratos if c["partner"] == "C2"]
    A["P13"] = {"offene_auftragspositionen": len(op), "offene_rechnungen": inv, "reklamationen": c8d, "vertraege": ctr}
    # P14 headcount
    emp = V.empleados
    act = [e for e in emp if e["eintritt"] <= "2026-11-30" and (not e["austritt"] or e["austritt"] >= "2026-11-30")]
    A["P14"] = {"aktiv_30_11_2026": len(act), "austritte": len([e for e in emp if e["austritt"]])}
    # P15 salary (permissions)
    g = [r for r in V.gehaltsanpassungen_2026 if r["name"] == "Stefan Braun"][0]
    A["P15"] = {"Stefan Braun 2026": g["gehalt_2026"], "2025": g["gehalt_2025"]}
    # P16 ZUGFeRD
    zf = [f for f in fv if f["format"].startswith("ZUGFeRD")]
    A["P16"] = {"anzahl": len(zf), "erste": min(f["datum"] for f in zf), "kunden": sorted({f["kunde"] for f in zf}, key=lambda c: int(c[1:]))}
    # P17 Brennwald rebate
    b = [f for f in fv if f["kunde"] == "C1" and f["grund"].startswith("Jahresbonus")]
    A["P17"] = [(f["beleg"], f["datum"], de(dec(f["netto"]))) for f in b]
    # P18 Brno first invoice
    A["P18"] = [(f["beleg"], f["art"], f["datum"], de(dec(f["netto"])), de(dec(f["ust"])), f["status"], f["bezug"])
                for f in fv if f["beleg"] in ("2530445", "2540012", "2530462")]
    # P19 Klein underbilled
    k = [r for r in dif if r["kunde"] == "C11"]
    A["P19"] = {"summe": de(-sum((dec(r["differenz"]) for r in k), Z)), "rechnungen": sorted({r["rechnung"] for r in k})}
    # P20 incoming formats
    win = [f for f in fc if "2026-06-01" <= f["eingang"] <= "2026-11-30"]
    A["P20"] = {"gesamt": dict(sorted(_count(fc, "format").items())), "jun_nov_2026": dict(sorted(_count(win, "format").items()))}
    # P21 expired supplier certificates at 30.11.2026
    A["P21"] = [(c["inhaber"], prov[c["inhaber"]]["name"], c["norm"], c["nr"], c["gueltig_bis"]) for c in V.certificados
                if c["inhaber"].startswith("S") and c["gueltig_bis"] < "2026-11-30"
                and not any(x["inhaber"] == c["inhaber"] and x["gueltig_bis"] >= "2026-11-30" for x in V.certificados)]
    # P22 Vellmar MTZ 2025 (allowed)
    vm = Z
    for l in fvl:
        f = IDX()["fv"][l["beleg"]]
        if f["kunde"] == "C4" and l["zeilenart"] == "mtz" and f["datum"][:4] == "2025":
            vm += dec(l["betrag"])
    A["P22"] = {"vellmar_mtz_2025": de(vm)}
    # P23 open receivables at end
    A["P23"] = {"offene_posten_debitoren_brutto": de(sum((dec(f["offen"]) * (1 if f["art"] == "RE" else -1) for f in fv), Z))}
    # P21 (cont.) Härterei Kocher: certificate expired 31.07.2026, goods still received
    rc = {r["wareneingang"]: r for r in V.recepciones if r["lieferant"] == "S009" and r["datum"] > "2026-07-31"}
    A["P21b"] = {"zertifikat_bis": [c["gueltig_bis"] for c in V.certificados if c["inhaber"] == "S009"][0],
                "wareneingaenge_danach": len(rc), "erster": min(r["datum"] for r in rc.values()),
                "letzter": max(r["datum"] for r in rc.values())}
    # P24 3.1 certificates missing for raw-material receipts Jun-Nov 2026
    w = [r for r in V.certificados_material if "2026-06-01" <= r["datum"] <= "2026-11-30"]
    miss = [r for r in w if r["abgelegt"] == "false"]
    A["P24"] = {"wareneingaenge": len(w), "ohne_zeugnis": len(miss),
                "lieferanten": sorted({prov[r["lieferant"]]["name"] for r in miss})}
    # P13 (cont.) Hessler quality agreement
    q = [c for c in V.contratos if c["vertrag_nr"] == "QSV-2023-002"][0]
    A["P13b"] = {"qsv_bis": q["gueltig_bis"], "rv_bis": [c["gueltig_bis"] for c in V.contratos if c["vertrag_nr"] == "RV-2023-002-N3"][0]}
    return A


def _count(rows, k):
    c = defaultdict(int)
    for r in rows:
        c[r[k]] += 1
    return c


def main():
    A = answers()
    path = os.path.join(CO, "_CONTROL", "preguntas_y_respuestas.md")
    print(json.dumps(A, ensure_ascii=False, indent=1))
    if not os.path.exists(path):
        print("no preguntas_y_respuestas.md yet")
        return 0
    md = open(path, encoding="utf-8").read()
    bad = []
    for q, a in A.items():
        nums = re.findall(r"\d{1,3}(?:\.\d{3})*,\d{2}", json.dumps(a, ensure_ascii=False))
        for n in nums:
            if n != "0,00" and n not in md:
                bad.append((q, n))
    print("missing in md:", bad if bad else "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
