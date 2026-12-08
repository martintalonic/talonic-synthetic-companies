"""SharePoint/Zertifikate: K&V's own management-system certificates, suppliers' ISO certificates and the
EN 10204 type 3.1 inspection certificates filed per raw-material receipt.

Interfaces (bytes identical to the archived files):
    cert_attachment(nr)          -> (filename, bytes, mime)   certificados.csv `nr`
    cert31_attachment(zeugnis)   -> (filename, bytes, mime)   certificados_material.csv `zeugnis`
"""
import re
from functools import lru_cache
from decimal import Decimal

import docs
from docs import mm, P, table, Spacer, KeepTogether, PageBreak, safe

from .base import (V, IDX, out, rel, register, KV, D, TD, pd, dd, de, qty, rng, hnum, supplier, supplier_ls,
                   in_docs, add_bd)
from . import base
from .qm_common import scan_bytes, save, letterhead

PDF = "application/pdf"

BODIES = {
    "CertAlb Zertifizierung GmbH": dict(name="CertAlb Zertifizierung GmbH", short="CertAlb", color="#7A1F2B",
                                        addr="Heilbronner Straße 212 · 70191 Stuttgart", akk="D-ZM-19084-01-00",
                                        sign=("Dipl.-Ing. Rainer Haug", "Leiter der Zertifizierungsstelle")),
    "Zertifizierungsstelle Süd (fiktiv)": dict(name="ZSS Zertifizierungsstelle Süd GmbH", short="ZSS", color="#1E5A3C",
                                               addr="Landsberger Straße 410 · 81241 München", akk="D-ZM-16412-01-00",
                                               sign=("Dr. Sigrid Pfaff", "Geschäftsführerin")),
    "QualiCert Rhein (fiktiv)": dict(name="QualiCert Rhein GmbH", short="QCR", color="#1F3F7A",
                                     addr="Rheinallee 88 · 55118 Mainz", akk="D-ZM-17733-01-00",
                                     sign=("Matthias Görres", "Zertifizierungsstelle")),
}
BODIES["Zertifizierungsstelle Süd GmbH"] = BODIES["Zertifizierungsstelle Süd (fiktiv)"]
BODIES["QualiCert Rhein GmbH"] = BODIES["QualiCert Rhein (fiktiv)"]

KV_SCOPE = {
    "IATF 16949": ("Herstellung von spanend bearbeiteten Präzisionsteilen (Drehen, Fräsen, Entgraten, Reinigen) aus "
                   "Stahl, nichtrostendem Stahl, Aluminium und Messing für die Automobilindustrie, insbesondere "
                   "Sensorgehäuse, Ventilgehäuse, Wellen und Bolzen.",
                   "Ausschluss: Produktentwicklung (Abschnitt 8.3) – keine Designverantwortung, Fertigung nach "
                   "Kundenzeichnung."),
    "ISO 9001:2015": ("Herstellung und Vertrieb von CNC-Dreh- und Frästeilen aus Stahl, nichtrostendem Stahl, "
                      "Aluminium und Messing nach Kundenzeichnung für die Automobilindustrie, Hydraulik, den "
                      "Maschinenbau und die Medizintechnik.", ""),
    "ISO 14001:2015": ("Umweltmanagementsystem für den Standort Reutlingen: spanende Fertigung von Präzisionsteilen, "
                       "Teilereinigung, Lager und Versand, Verwaltung.", ""),
    "ISO 13485:2016": ("Lohnfertigung von Komponenten für chirurgische und endoskopische Instrumente aus nichtrostendem "
                       "Stahl (1.4305, 1.4404) nach Kundenspezifikation einschließlich Reinigung, Passivierung "
                       "(Fremdvergabe) und Laserbeschriftung (Fremdvergabe).",
                       "Nicht anwendbar: 7.3 Entwicklung; 7.5.5 sterile Medizinprodukte; 7.5.3 Installation; "
                       "7.5.4 Instandhaltung."),
}
FIRST = {"IATF 16949": D(2018, 6, 12), "ISO 9001:2015": D(1996, 5, 8), "ISO 14001:2015": D(2011, 11, 20),
         "ISO 13485:2016": D(2014, 3, 15)}

SUP_SCOPE = {
    "rohmaterial": "Handel, Lagerung, Zuschnitt und Anarbeitung von Stab- und Profilmaterial aus {m}",
    "prozesse": "{p} von Metallteilen in Lohnfertigung",
    "werkzeuge": "Herstellung und Vertrieb von Präzisionswerkzeugen und Betriebsmitteln für die Zerspanung",
    "instandhaltung": "Service, Instandhaltung und Reparatur von Werkzeugmaschinen",
    "logistik": "Nationale und internationale Transport- und Speditionsleistungen, Lagerlogistik",
    "dienstleistung": "Erbringung von Dienstleistungen für Industriekunden",
}


def _sup_scope(s):
    g = s["gruppe"]
    n = s["name"]
    if g == "rohmaterial":
        m = ("nichtrostendem Stahl" if "Edelstahl" in n else "Aluminium" if "Alu" in n else "Messing und Kupferlegierungen"
             if "Messing" in n else "Kunststoffen" if "Kunststoff" in n else "Präzisionsrohren aus nichtrostendem Stahl"
             if "rohr" in n.lower() else "Titan und Sondermetallen" if "Sonder" in n else "Blankstahl und Qualitätsstahl")
        return SUP_SCOPE[g].format(m=m)
    if g == "prozesse":
        p = ("Wärmebehandlung (Vergüten, Einsatzhärten, Nitrieren)" if "Härte" in n else
             "Galvanische Oberflächenveredelung und Eloxieren" if "Galvano" in n or "Elox" in n else
             "Schleifbearbeitung (Rund- und Flachschleifen)" if "Schleif" in n else
             "Gleitschleifen, Entgraten und Reinigen" if "Gleit" in n or "Entgrat" in n else
             "Passivieren und Beizen von nichtrostendem Stahl" if "Passiv" in n or "Beiz" in n else
             "Laserbeschriftung und -markierung" if "Laser" in n else "Mechanische Bearbeitung")
        return SUP_SCOPE[g].format(p=p)
    return SUP_SCOPE.get(g, SUP_SCOPE["dienstleistung"])


def _signature_block(seed, name, role, place_date):
    return table([[P(place_date, "s"), docs.Signature(seed, w=48 * mm, h_=13 * mm)],
                  ["", P(f"{name}\n{role}", "s")]], [90 * mm, 70 * mm], header=False, grid=False, pad=1)


def _cert_story(r, body, holder, addr_lines, scope, excl, site_lines, iatf_no=None, first=None, audit=None):
    S = docs.styles(10)
    st = [Spacer(1, 6 * mm), P("ZERTIFIKAT", "h1", S), P(f"Managementsystem nach {r['norm'].replace('IATF 16949', 'IATF 16949:2016')}", "h2", S),
          Spacer(1, 5 * mm),
          P(f"Die Zertifizierungsstelle der {body['name']} bescheinigt hiermit, dass das Unternehmen", "j", S),
          Spacer(1, 2 * mm)]
    st += [P(holder, "h2", S)] + [P(l, "n", S) for l in addr_lines] + [Spacer(1, 4 * mm)]
    st += [P(f"für den Geltungsbereich", "j", S), P(scope, "b", S)]
    if excl:
        st.append(P(excl, "s", S))
    st += [Spacer(1, 3 * mm),
           P(f"ein Managementsystem eingeführt hat und anwendet, das die Anforderungen der Norm {r['norm']} erfüllt. "
             f"Der Nachweis wurde durch ein Audit erbracht (Auditbericht {audit}).", "j", S), Spacer(1, 4 * mm)]
    pairs = [("Zertifikat-Registrier-Nr.", r["nr"])]
    if iatf_no:
        pairs.append(("IATF-Zertifikat-Nr.", iatf_no))
    pairs += [("Gültig ab", dd(r["gueltig_ab"])), ("Gültig bis", dd(r["gueltig_bis"]))]
    if first:
        pairs.append(("Erstzertifizierung", dd(first)))
    st.append(table([[a, b] for a, b in pairs], [55 * mm, 70 * mm], header=False, grid=False, font_size=9.5, pad=1.5))
    if site_lines:
        st += [Spacer(1, 3 * mm), P("Zertifizierte Standorte: " + "; ".join(site_lines), "s", S)]
    st += [Spacer(1, 10 * mm),
           _signature_block(("cert", r["nr"]), body["sign"][0], body["sign"][1],
                            f"{body['addr'].split('·')[-1].strip().split(' ', 1)[1]}, {dd(r['gueltig_ab'])}"),
           Spacer(1, 6 * mm),
           P(f"Die Gültigkeit dieses Zertifikats setzt die erfolgreiche Durchführung der jährlichen Überwachungsaudits "
             f"voraus. Akkreditiert nach DIN EN ISO/IEC 17021-1, Akkreditierungsnummer {body['akk']}. "
             f"Die Gültigkeit kann unter www.{body['short'].lower()}-zert.de geprüft werden.", "xs", S)]
    return st


def _cert_page(body):
    def _p(c, doc):
        W, H = doc.pagesize
        c.saveState()
        c.setStrokeColor(docs.colors.HexColor(body["color"]))
        c.setLineWidth(3)
        c.rect(10 * mm, 10 * mm, W - 20 * mm, H - 20 * mm)
        c.setLineWidth(0.6)
        c.rect(12.5 * mm, 12.5 * mm, W - 25 * mm, H - 25 * mm)
        c.setFillColor(docs.colors.HexColor(body["color"]))
        c.circle(W - 34 * mm, H - 34 * mm, 12 * mm, stroke=0, fill=1)
        c.setFillColor(docs.colors.white)
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(W - 34 * mm, H - 35.5 * mm, body["short"])
        c.setFillColor(docs.colors.HexColor(body["color"]))
        c.setFont("Helvetica-Bold", 10)
        c.drawString(20 * mm, H - 24 * mm, safe(body["name"]))
        c.setFont("Helvetica", 7)
        c.setFillColor(docs.colors.HexColor("#444444"))
        c.drawString(20 * mm, H - 28 * mm, safe(body["addr"]))
        c.restoreState()
    return _p


def _iatf_annex(r, body):
    S = docs.styles(9)
    rows = [["Standort / Funktion", "Adresse", "Tätigkeit"],
            ["Fertigungsstandort", f"{KV['street']}, {KV['plz']} {KV['city']}",
             "Drehen, Fräsen, Entgraten, Teilereinigung, Prüfung, Verpackung und Versand"],
            ["Unterstützungsfunktion (vor Ort)", "wie oben", "Einkauf, Vertrieb, Qualitätsmanagement, Logistik, Personal"]]
    return [PageBreak(), Spacer(1, 8 * mm), P(f"Anlage zum Zertifikat {r['nr']}", "h2", S),
            P("Zertifizierter Fertigungsstandort und Unterstützungsfunktionen", "n", S), Spacer(1, 3 * mm),
            table(rows, [48 * mm, 55 * mm, 70 * mm], font_size=8.5),
            Spacer(1, 5 * mm),
            P("Kundenspezifische Anforderungen (CSR) wurden im Audit berücksichtigt. Das Zertifikat gilt nur in "
              "Verbindung mit dem Hauptzertifikat.", "s", S)]


@lru_cache(None)
def _own(nr):
    r = next(x for x in V.certificados if x["nr"] == nr)
    body = BODIES[r["aussteller"]]
    norm = r["norm"]
    key = "IATF 16949" if norm.startswith("IATF") else norm
    scope, excl = KV_SCOPE[key]
    ga = pd(r["gueltig_ab"])
    audit = f"{body['short']}-AB-{ga.year}-{hnum('ab', nr, mod=9000) + 1000}"
    iatf = f"0{hnum('iatf', nr, mod=400000) + 400000}" if key == "IATF 16949" else None
    st = _cert_story(r, body, KV["name"], [KV["street"], f"{KV['plz']} {KV['city']}", "Deutschland"], scope, excl,
                     [f"{KV['street']}, {KV['plz']} {KV['city']}"], iatf, FIRST[key], audit)
    if key == "IATF 16949":
        st += _iatf_annex(r, body)
    pdf = docs.pdf_bytes(st, title=f"Zertifikat {norm} {r['nr']}", author=body["name"], creator=body["name"],
                         on_page=_cert_page(body), margins=(22, 22, 42, 22))
    names = {"IATF-0731-2024": "IATF 16949 Zertifikat K&V 2024-2027.pdf",
             "QM-0731-2024": "Zertifikat ISO 9001 QM-0731-2024.pdf",
             "UM-0731-2023": "ISO 14001_UM-0731-2023.pdf",
             "UM-0731-2026": "ISO14001 Zertifikat 2026 NEU.pdf",
             "MP-0731-2023": "ISO 13485 Zertifikat MP-0731-2023.pdf",
             "MP-0731-2026": "Zertifikat_ISO13485_MP-0731-2026.pdf"}
    return names.get(nr, f"Zertifikat {nr}.pdf"), pdf, PDF


@lru_cache(None)
def _sup(nr):
    r = next(x for x in V.certificados if x["nr"] == nr)
    s = supplier(r["inhaber"])
    body = BODIES[r["aussteller"]]
    ga = pd(r["gueltig_ab"])
    scope = _sup_scope(s)
    if r["norm"].startswith("ISO 13485"):
        scope += " für Hersteller von Medizinprodukten"
    st = _cert_story(r, body, s["name"], [s["street"], f"{s['plz']} {s['ort']}", "Deutschland" if s["land"] == "DE" else s["land"]],
                     scope, "", [], None, D(ga.year - 3 * (1 + hnum('fz', nr, mod=4)), ga.month, 1),
                     f"{body['short']}-AB-{ga.year}-{hnum('ab', nr, mod=9000) + 1000}")
    pdf = docs.pdf_bytes(st, title=f"Zertifikat {r['norm']}", author=body["name"], creator=body["name"],
                         on_page=_cert_page(body), margins=(22, 22, 42, 22))
    v = hnum("supfn", nr, mod=5)
    ny = r["gueltig_bis"][:4]
    short = s["short"]
    norm = r["norm"].split(":")[0].replace(" ", "")
    fn = [f"{short} - ISO-Zertifikat {ga.year}.pdf", f"Zertifikat_{norm}_{r['nr']}.pdf", f"Cert {norm} {short} bis {ny}.pdf",
          f"{norm} {short} {ga.year}.pdf", f"Scan_Zertifikat_{short.replace(' ', '_')}_{ga.year}.pdf"][v]
    if v == 4:
        pdf = scan_bytes(pdf, ("supcert", nr), when=ga + TD(days=20))
    return fn, pdf, PDF


def cert_attachment(nr):
    r = next(x for x in V.certificados if x["nr"] == nr)
    return _own(nr) if r["inhaber"] == "K&V" else _sup(nr)


def cert_folder(r):
    if r["inhaber"] == "K&V":
        return out("zert", "Eigene Zertifikate")
    return out("zert", "Lieferantenzertifikate", supplier(r["inhaber"])["short"])


# ---------------------------------------------------------------- EN 10204 3.1
GRADES = {
    # key: (name, werkstoffnr, norm, product, elements[(el, min, max, decimals)], mech[(label, lo, hi, unit)], extra tests)
    "11SMnPb30": ("11SMnPb30+C", "1.0718", "EN 10277:2018", "Blankstahl rund, gezogen",
                  [("C", None, .14, 3), ("Si", None, .05, 3), ("Mn", .90, 1.30, 2), ("P", None, .11, 3), ("S", .27, .33, 3),
                   ("Pb", .20, .35, 2)],
                  [("Rm [MPa]", 460, 710), ("Rp0,2 [MPa]", 375, None), ("A [%]", 7, None), ("Härte [HB]", 140, 210)],
                  ["Oberflächenprüfung visuell: i. O.", "Maßprüfung Durchmesser und Geradheit: i. O."]),
    "42CrMo4": ("42CrMo4+QT", "1.7225", "EN ISO 683-2:2018 / EN 10277:2018", "Blankstahl rund, geschält, vergütet",
                [("C", .38, .45, 3), ("Si", None, .40, 2), ("Mn", .60, .90, 2), ("P", None, .025, 3), ("S", None, .035, 3),
                 ("Cr", .90, 1.20, 2), ("Mo", .15, .30, 2)],
                [("Rm [MPa]", 900, 1100), ("Rp0,2 [MPa]", 650, None), ("A [%]", 12, None), ("KV +20 °C [J]", 35, None)],
                ["Ultraschallprüfung EN 10308 Qualitätsklasse 3: i. O.", "Oberflächenprüfung Wirbelstrom: i. O."]),
    "C45": ("C45+C", "1.0503", "EN 10277:2018", "Blankstahl rund, gezogen",
            [("C", .42, .50, 3), ("Si", None, .40, 2), ("Mn", .50, .80, 2), ("P", None, .030, 3), ("S", None, .035, 3),
             ("Cr", None, .40, 2), ("Mo", None, .10, 2), ("Ni", None, .40, 2)],
            [("Rm [MPa]", 650, 880), ("Rp0,2 [MPa]", 500, None), ("A [%]", 8, None), ("Härte [HB]", 190, 260)],
            ["Oberflächenprüfung visuell: i. O.", "Maßprüfung Durchmesser und Geradheit: i. O."]),
    "1.4305": ("X8CrNiS18-9", "1.4305", "EN 10088-3:2014", "Stabstahl rund, blank gezogen",
               [("C", None, .10, 3), ("Si", None, 1.0, 2), ("Mn", None, 2.0, 2), ("P", None, .045, 3), ("S", .15, .35, 3),
                ("Cr", 17.0, 19.0, 2), ("Ni", 8.0, 10.0, 2), ("Cu", None, 1.0, 2), ("N", None, .10, 3)],
               [("Rm [MPa]", 500, 750), ("Rp0,2 [MPa]", 190, None), ("A [%]", 35, None), ("Härte [HB]", None, 230)],
               ["Prüfung auf interkristalline Korrosion EN ISO 3651-2: bestanden", "Verwechslungsprüfung (Spektrometer): i. O."]),
    "1.4404": ("X2CrNiMo17-12-2", "1.4404", "EN 10088-3:2014 / ASTM A276", "Stabstahl rund, blank gezogen",
               [("C", None, .030, 3), ("Si", None, 1.0, 2), ("Mn", None, 2.0, 2), ("P", None, .045, 3), ("S", None, .030, 3),
                ("Cr", 16.5, 18.5, 2), ("Mo", 2.0, 2.5, 2), ("Ni", 10.0, 13.0, 2), ("N", None, .10, 3)],
               [("Rm [MPa]", 500, 700), ("Rp0,2 [MPa]", 200, None), ("Rp1,0 [MPa]", 235, None), ("A [%]", 40, None)],
               ["Prüfung auf interkristalline Korrosion EN ISO 3651-2: bestanden", "Ferritgehalt < 1 %: i. O.",
                "Verwechslungsprüfung (Spektrometer): i. O."]),
    "1.4301": ("X5CrNi18-10", "1.4301", "EN 10216-5:2021 / EN 10088-2", "Präzisionsrohr nahtlos, kaltgezogen, blankgeglüht",
               [("C", None, .07, 3), ("Si", None, 1.0, 2), ("Mn", None, 2.0, 2), ("P", None, .045, 3), ("S", None, .015, 3),
                ("Cr", 17.5, 19.5, 2), ("Ni", 8.0, 10.5, 2), ("N", None, .10, 3)],
               [("Rm [MPa]", 500, 700), ("Rp0,2 [MPa]", 195, None), ("A [%]", 35, None)],
               ["Dichtheitsprüfung Wirbelstrom EN ISO 10893-1: i. O.", "Aufweitversuch: i. O.",
                "Prüfung auf interkristalline Korrosion EN ISO 3651-2: bestanden"]),
    "Titan": ("Ti-6Al-4V ELI (Grade 5)", "3.7165", "ASTM F136-13 / ISO 5832-3", "Stab rund, geschliffen",
              [("Al", 5.5, 6.5, 2), ("V", 3.5, 4.5, 2), ("Fe", None, .25, 2), ("O", None, .13, 3), ("C", None, .08, 3),
               ("N", None, .05, 3), ("H", None, .012, 4)],
              [("Rm [MPa]", 860, None), ("Rp0,2 [MPa]", 795, None), ("A [%]", 10, None), ("Z [%]", 25, None)],
              ["Gefüge alpha-beta, Prüfung nach ASTM F136: i. O.", "Ultraschallprüfung AMS 2631 Klasse A1: i. O."]),
}


def _grade_key(mat):
    for k in ("11SMnPb30", "42CrMo4", "C45", "1.4305", "1.4404", "1.4301", "Titan"):
        if k in mat:
            return k
    return "C45"


def _val(r, lo, hi, dec_):
    if lo is None:
        v = hi * r.uniform(.25, .85)
    elif hi is None:
        v = lo * r.uniform(1.03, 1.18)
    else:
        v = lo + (hi - lo) * r.uniform(.2, .8)
    return f"{v:.{dec_}f}".replace(".", ",")


def _mech(r, lo, hi):
    if lo and hi:
        v = lo + (hi - lo) * r.uniform(.2, .8)
    elif lo:
        v = lo * r.uniform(1.03, 1.18)
    else:
        v = hi * r.uniform(.72, .95)
    return str(int(round(v)))


def _mill_letterhead(s):
    lines = [f"{s['street']} · {s['plz']} {s['ort']}", f"Tel. {s['tel']} · {s['web']}", "Qualitätssicherung / Werksprüfung"]
    return letterhead(s["name"], lines, color=["#334A5E", "#5C3A1E", "#2F4F2F", "#4B2E5E", "#2E4A6B", "#5E2E2E"][s["layout"]],
                      logo_text="".join(w[0] for w in s["short"].split()[:2]).upper())


@lru_cache(None)
def _cm_rows():
    return {r["zeugnis"]: r for r in V.certificados_material}


@lru_cache(None)
def cert31_attachment(zeugnis):
    r = _cm_rows()[zeugnis]
    s = supplier(r["lieferant"])
    rr = rng("31", zeugnis)
    key = _grade_key(r["material"])
    name, wnr, norm, product, els, mech, tests = GRADES[key]
    rc = [x for x in IDX()["rc"][r["wareneingang"]] if x["text"] == r["material"]] or IDX()["rc"][r["wareneingang"]]
    line = rc[0]
    weight = Decimal(line["menge"])
    dia = re.search(r"Ø([\d,]+(?:x[\d,]+)?)", r["material"])
    dim = dia.group(1) if dia else ""
    tol = "h9" if "h9" in r["material"] else ("D4/T3" if "rohr" in r["material"] else "h11")
    length = "3.000 mm (Herstelllänge)" if "rohr" not in r["material"] else "6.000 mm ± 50"
    when = pd(r["datum"]) - TD(days=1 + hnum("cd", zeugnis, mod=4))
    S = docs.styles(8)
    st = [P("ABNAHMEPRÜFZEUGNIS 3.1 nach EN 10204:2004", "h2", S),
          P("Inspection certificate 3.1 according to EN 10204:2004", "s", S), Spacer(1, 3 * mm)]
    head = [("Zeugnis-Nr. / Certificate no.", zeugnis), ("Datum / Date", dd(when)),
            ("Besteller / Purchaser", f"{KV['name']}, {KV['plz']} {KV['city']}"),
            ("Bestell-Nr. Besteller / Order no.", line["bestellung"]),
            ("Unser Auftrag / Our order", f"A{hnum('ao', zeugnis, mod=900000) + 100000}"),
            ("Lieferschein / Delivery note", supplier_ls(s["code"], r["wareneingang"])),
            ("Erzeugnis / Product", product), ("Werkstoff / Material", f"{name} ({wnr})"),
            ("Liefervorschrift / Standard", norm), ("Abmessung / Dimension", f"Ø {dim} mm, Toleranz {tol}, {length}"),
            ("Schmelze / Heat no.", r["schmelze"]), ("Liefermenge / Quantity", f"{qty(weight, 'kg')} netto")]
    st.append(table([[a, b] for a, b in head], [62 * mm, 112 * mm], header=False, font_size=8))
    st += [Spacer(1, 3 * mm), P("Chemische Zusammensetzung (Schmelzanalyse) in Masse-% / Chemical composition (ladle) wt.-%", "b", S)]
    hdr = ["", *[e[0] for e in els]]
    smin = ["min.", *[("" if e[1] is None else f"{e[1]:.{e[3]}f}".replace(".", ",")) for e in els]]
    smax = ["max.", *[f"{e[2]:.{e[3]}f}".replace(".", ",") for e in els]]
    ist = ["Ist / Actual", *[_val(rr, e[1], e[2], e[3]) for e in els]]
    w = (174 * mm - 24 * mm) / len(els)
    st.append(table([hdr, smin, smax, ist], [24 * mm] + [w] * len(els), font_size=7.5, right=tuple(range(1, len(els) + 1))))
    st += [Spacer(1, 3 * mm), P("Mechanisch-technologische Prüfung / Mechanical properties (Raumtemperatur)", "b", S)]
    mh = ["Probe / Sample"] + [m[0] for m in mech]
    sm = ["Soll / Required"] + [(f"{m[1]}–{m[2]}" if m[1] and m[2] else f"≥ {m[1]}" if m[1] else f"≤ {m[2]}") for m in mech]
    rows_ = [mh, sm]
    for i in range(1 + hnum("np", zeugnis, mod=2)):
        rows_.append([f"{r['schmelze'].split()[-1]}-{i + 1} (längs)"] +
                     [_mech(rr, m[1], m[2]) for m in mech])
    w = (174 * mm - 40 * mm) / len(mech)
    st.append(table(rows_, [40 * mm] + [w] * len(mech), font_size=7.5, right=tuple(range(1, len(mech) + 1))))
    st += [Spacer(1, 3 * mm), P("Weitere Prüfungen / Further tests", "b", S)]
    st += [P("• " + t, "s", S) for t in tests + ["Radioaktivitätsprüfung: keine Kontamination festgestellt",
                                                   "Kennzeichnung: Schmelze und Werkstoff je Bund / Stab (Farbe + Etikett)"]]
    st += [Spacer(1, 4 * mm),
           P("Wir bestätigen, dass die gelieferten Erzeugnisse den Vereinbarungen bei der Bestellung entsprechen. "
             "We hereby certify that the material described above complies with the terms of the order.", "s", S),
           Spacer(1, 3 * mm)]
    insp = f"{rr.choice(['Jürgen', 'Klaus', 'Sabine', 'Bernd', 'Heike', 'Oliver'])} {rr.choice(['Wössner', 'Brenner', 'Kugler', 'Seeger', 'Mack', 'Ostertag'])}"
    st.append(table([[docs.Stamp([s["short"].upper(), "Werkssachverständiger", "Abnahme 3.1"], seed=("st31", zeugnis), w=54 * mm,
                                 color="#1F3F7A"),
                      docs.Signature(("sig31", zeugnis), w=42 * mm),
                      P(f"{insp}\nvom Fertigungsbetrieb unabhängiger\nAbnahmebeauftragter", "s", S)]],
                    [50 * mm, 50 * mm, 70 * mm], header=False, grid=False))
    pdf = docs.pdf_bytes(st, title=f"APZ 3.1 {zeugnis}", author=s["name"], creator="QS-Zeugnisdruck",
                         on_page=_mill_letterhead(s), margins=(18, 18, 32, 18))
    scanned = r["lieferant"] == "S002" or hnum("scan31", zeugnis, mod=5) == 0
    if scanned:
        pdf = scan_bytes(pdf, ("scan31", zeugnis), when=pd(r["datum"]))
    hs = r["schmelze"].replace(" ", "")
    v = {"S001": f"APZ_{zeugnis}_{hs}.pdf", "S003": f"Brehm {zeugnis}.pdf",
         "S002": f"Scan_{pd(r['datum']).strftime('%Y%m%d')}_{hnum('sn', zeugnis, mod=900) + 100}.pdf",
         "S007": f"Zeugnis {hs} Präzisrohr.pdf", "S008": f"3.1_Cert_{hs}.pdf"}
    fn = v.get(r["lieferant"], f"3.1 {zeugnis}.pdf")
    if scanned and r["lieferant"] != "S002":
        fn = f"Scan_{pd(r['datum']).strftime('%Y%m%d')}_{hnum('sn', zeugnis, mod=900) + 100}.pdf"
    return fn, pdf, PDF


def run():
    n = 0
    certs = list(V.certificados)
    cms = [r for r in V.certificados_material if r["abgelegt"] == "true" and in_docs(r["datum"])]
    if base.SAMPLE:
        certs = [c for c in certs if c["nr"] in ("IATF-0731-2024", "MP-0731-2026")]
        certs.append(next(c for c in V.certificados if c["inhaber"] != "K&V" and hnum("supfn", c["nr"], mod=5) != 4))
        sc = [c for c in V.certificados if c["inhaber"] != "K&V" and hnum("supfn", c["nr"], mod=5) == 4]
        certs += sc[:1]
        clean = [r for r in cms if not (r["lieferant"] == "S002" or hnum("scan31", r["zeugnis"], mod=5) == 0)]
        scn = [r for r in cms if r["lieferant"] == "S002" or hnum("scan31", r["zeugnis"], mod=5) == 0]
        stain = [r for r in clean if "1.4404" in r["material"]]
        cms = (stain[:1] or clean[:1]) + scn[:1]
    for c in certs:
        fn, data, _ = cert_attachment(c["nr"])
        p = save(f"{cert_folder(c)}/{fn}", data)
        register("certificados", nr=c["nr"], inhaber=c["inhaber"], norm=c["norm"], gueltig_bis=c["gueltig_bis"], ruta=rel(p))
        n += 1
    for r in cms:
        fn, data, _ = cert31_attachment(r["zeugnis"])
        d_ = pd(r["datum"])
        p = save(out("zert", "Werkstoffzeugnisse 3.1", f"{d_.year}", f"{d_.month:02d}", fn), data)
        register("certificados_material", zeugnis=r["zeugnis"], wareneingang=r["wareneingang"], lieferant=r["lieferant"],
                 schmelze=r["schmelze"], datum=r["datum"], ruta=rel(p))
        n += 1
    return n
