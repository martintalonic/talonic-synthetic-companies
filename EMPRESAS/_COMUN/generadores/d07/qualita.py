"""Quality and regulatory files on the server (Archivos - Server/Qualità e Regolatorio).

- Certificazioni CE-MDR/<manufacturer>/: the notified-body certificates (each body with its own layout and language),
  Arnoldi's extension letter under Reg. (EU) 2023/607 and the EU declarations of conformity in the manufacturer's language.
- Registro certificati CE-MDR.xlsx: Elena Marino's register, one row per item.
- Avvisi di sicurezza e richiami/: Valtrebbia's FSN (FSCA-VT-2026-07) with the reply form, Kessler's recall letter
  (German + Italian translation), Medivalle's letters to every notified customer and the FSCA register.

Byte builders (for email attachments): cert_pdf_bytes, doc_pdf_bytes, proroga_letter_bytes, fsca_notice_bytes,
recall_letter_bytes, fsca_customer_letter_bytes, fsca_reply_form_bytes.
"""
import datetime as dt
import os
from collections import defaultdict

from reportlab.platypus import Spacer, PageBreak, KeepTogether

from .base import (D, R, out, SRV, REG, pick, sample, ART, CERT, DOC, NB, SUP, CLI, FSCA, FSCA_CLI, DDT, DLINES, LOT, P,
                   ELENA, RAGIONE, PIVA, SEDE_TXT, PEC_ADDR, TEL, dd, d_it, d_en, d_de, d_long, medivalle_letterhead,
                   cert_of_item, TODAY)

mm = D.mm
QR_DIR = ("Qualità e Regolatorio",)

# ------------------------------------------------------------------ shared data about manufacturers and families
MFR_LANG = {"M01": "it", "M02": "it", "M03": "it", "M04": "de", "M05": "de", "M06": "de", "M07": "en", "M08": "en"}
SRN = {"M01": "IT-MF-000004127", "M02": "IT-MF-000011893", "M03": "IT-MF-000006652", "M04": "DE-MF-000008841",
       "M05": "DE-MF-000005209", "M06": "DE-MF-000013377", "M07": "GB-MF-000021904", "M08": "DK-MF-000003318"}
SIGNER = {  # who signs the manufacturer's DoC
    "M01": ("Dott.ssa Marta Silvestri", "Regulatory Affairs Manager"),
    "M02": ("Ing. Chiara Vezzali", "Quality & Regulatory Manager"),
    "M03": ("Dott. Ivano Gualdi", "Responsabile Assicurazione Qualità"),
    "M04": ("Dr. Katrin Hollmann", "Leiterin Regulatory Affairs"),
    "M05": ("Michael Brugger", "Qualitätsmanagementbeauftragter"),
    "M06": ("Birgit Eberle", "Leiterin Qualitätssicherung"),
    "M07": ("Dr. Helen Whitcombe", "Head of Regulatory Affairs"),
    "M08": ("Rasmus Holm", "QA/RA Manager"),
}
HAVERFORD_LEGAL = ("Haverford Surgical Ltd", "22 Kirkstall Road, Leeds LS3 1JN, United Kingdom")


def grp(item):
    """Product group key of an item (used for DoC, data sheets and certificate scopes)."""
    p = item.split("-")[1]
    if item.startswith("MV-MED-AG"):
        return "MEDAG"
    return {"CVC": "CVC", "PICC": "CVC", "VCO": "VIT", "VSP": "VIT", "RUB": "ACC", "PRL": "ACC", "FIL": "ACCR",
            "MAS": "ACCR", "PAL": "ACCR"}.get(p, p)


GROUP = {  # group: (manufacturer, name in manufacturer language, classification rule, sterilisation, standards)
    "CVC": ("M01", "Cateteri venosi centrali e PICC in poliuretano", "Regola 7 (Allegato VIII MDR)", "Ossido di etilene (EN ISO 11135)",
            ["EN ISO 10555-1:2013", "EN ISO 10555-3:2013", "EN ISO 80369-7:2021", "EN ISO 10993-1:2020", "EN ISO 11135:2014"]),
    "AGC": ("M01", "Cateteri venosi periferici di sicurezza (aghi cannula)", "Regola 6 (Allegato VIII MDR)", "Ossido di etilene (EN ISO 11135)",
            ["EN ISO 10555-1:2013", "EN ISO 10555-5:2013", "EN ISO 23908:2013", "EN ISO 10993-1:2020"]),
    "INF": ("M01", "Set per infusione a gravità e per pompa", "Regola 2 (Allegato VIII MDR)", "Ossido di etilene (EN ISO 11135)",
            ["EN ISO 8536-4:2020", "EN ISO 8536-8:2015", "EN ISO 80369-7:2021", "EN ISO 10993-1:2020"]),
    "VIT": ("M02", "Viti per osteosintesi in lega di titanio Ti-6Al-4V", "Regola 8 (Allegato VIII MDR)", "Irraggiamento gamma (EN ISO 11137-1)",
            ["ISO 5832-3:2021", "ASTM F543-17", "EN ISO 14630:2012", "EN ISO 11137-1:2015"]),
    "PLC": ("M02", "Placche a stabilità angolare in lega di titanio", "Regola 8 (Allegato VIII MDR)", "Irraggiamento gamma (EN ISO 11137-1)",
            ["ISO 5832-3:2021", "ASTM F382-17", "EN ISO 14630:2012", "EN ISO 11137-1:2015"]),
    "SIR": ("M03", "Siringhe ipodermiche monouso sterili luer lock", "Regola 2 (Allegato IX Dir. 93/42/CEE)", "Irraggiamento gamma (EN ISO 11137-1)",
            ["EN ISO 7886-1:2018", "EN ISO 80369-7:2021", "EN ISO 11137-1:2015"]),
    "AGO": ("M03", "Aghi ipodermici monouso sterili", "Regola 6 (Allegato IX Dir. 93/42/CEE)", "Irraggiamento gamma (EN ISO 11137-1)",
            ["EN ISO 7864:2016", "EN ISO 9626:2016", "EN ISO 6009:2016"]),
    "ACC": ("M03", "Rubinetti e prolunghe per infusione", "Regola 2 (Allegato IX Dir. 93/42/CEE)", "Ossido di etilene (EN ISO 11135)",
            ["EN ISO 80369-7:2021", "EN ISO 8536-4:2020", "EN ISO 11135:2014"]),
    "TEL": ("M04", "Sterile OP-Abdecktücher und Abdeck-Sets / Sterile surgical drapes and drape kits", "Regel 1 (Anhang VIII MDR)",
            "Ethylenoxid (EN ISO 11135)", ["EN 13795-1:2019", "EN ISO 11135:2014", "EN ISO 11607-1:2020"]),
    "CAM": ("M04", "Sterile verstärkte OP-Mäntel / Sterile reinforced surgical gowns", "Regel 1 (Anhang VIII MDR)",
            "Ethylenoxid (EN ISO 11135)", ["EN 13795-1:2019", "EN ISO 11135:2014", "EN ISO 11607-1:2020"]),
    "MEDAG": ("M05", "Silberhaltige Polyurethan-Schaumverbände / Silver polyurethane foam dressings", "Regel 14 (Anhang VIII MDR)",
              "Gammabestrahlung (EN ISO 11137-1)", ["EN 13726-1:2002", "EN ISO 10993-1:2020", "EN ISO 11137-1:2015"]),
    "MED": ("M05", "Wundauflagen: Schaum, Hydrokolloid, Alginat, Wundschnellverband / Wound dressings", "Regel 4 (Anhang VIII MDR)",
            "Gammabestrahlung (EN ISO 11137-1)", ["EN 13726-1:2002", "EN ISO 10993-1:2020", "EN ISO 11137-1:2015"]),
    "GUA": ("M06", "Nitril-Untersuchungshandschuhe, puderfrei, unsteril / Nitrile examination gloves", "Regel 1 (Anhang VIII MDR)",
            "unsteril", ["EN 455-1:2020", "EN 455-2:2015", "EN 455-3:2015", "EN 455-4:2009", "EN ISO 374-1:2016"]),
    "STA": ("M07", "Single-use linear cutting, circular and skin staplers and reloads", "Rule 7 (Annex VIII MDR)",
            "Ethylene oxide (EN ISO 11135)", ["EN ISO 14630:2012", "EN ISO 10993-1:2020", "EN ISO 11135:2014", "EN ISO 11607-1:2020"]),
    "CIR": ("M08", "Anaesthesia breathing systems (adult coaxial and paediatric)", "Rule 2 (Annex VIII MDR)", "non-sterile, clean",
            ["EN ISO 5367:2014", "EN ISO 80601-2-12:2020", "EN ISO 5356-1:2015"]),
    "ACCR": ("M08", "HME filters, oxygen masks and reservoir bags", "Rule 2 (Annex VIII MDR)", "non-sterile, clean",
             ["EN ISO 23328-1:2008", "EN ISO 23328-2:2009", "EN ISO 9360-1:2009", "EN ISO 5356-1:2015"]),
}
# item names in the manufacturer's language (German / English manufacturers)
FOREIGN_NAME = {
    "MV-TEL-U150": "Universal-Abdecktuch 150 x 200 cm, Vlies, steril", "MV-TEL-KIT1": "Abdeck-Set Laparotomie, steril",
    "MV-TEL-KIT2": "Abdeck-Set Kniearthroskopie, steril", "MV-CAM-RL": "OP-Mantel verstärkt, Größe L, steril",
    "MV-CAM-RXL": "OP-Mantel verstärkt, Größe XL, steril", "MV-TEL-MAY": "Mayo-Tischbezug 80 x 145 cm, steril",
    "MV-MED-AG10": "PU-Schaumverband mit Silber 10 x 10 cm, steril", "MV-MED-AG15": "PU-Schaumverband mit Silber 15 x 15 cm, steril",
    "MV-MED-SC10": "PU-Schaumverband mit Haftrand 10 x 10 cm, steril", "MV-MED-ID20": "Hydrokolloidverband 20 x 20 cm, steril",
    "MV-MED-ALG": "Calciumalginat-Kompresse 10 x 10 cm, steril", "MV-MED-TNT": "Postoperativer Wundverband Vlies 10 x 25 cm, steril",
    "MV-GUA-NS": "Nitril-Untersuchungshandschuh puderfrei, unsteril, Gr. S (100 St.)",
    "MV-GUA-NM": "Nitril-Untersuchungshandschuh puderfrei, unsteril, Gr. M (100 St.)",
    "MV-GUA-NL": "Nitril-Untersuchungshandschuh puderfrei, unsteril, Gr. L (100 St.)",
    "MV-STA-LIN60": "Linear cutting stapler 60 mm, single use", "MV-STA-RIC60B": "Reload for linear cutter 60 mm, medium tissue (blue)",
    "MV-STA-RIC60V": "Reload for linear cutter 60 mm, thick tissue (green)", "MV-STA-CIR28": "Circular stapler 28 mm, single use",
    "MV-STA-CUT": "Skin stapler, 35 staples, single use", "MV-CIR-AD180": "Adult coaxial anaesthesia breathing system 180 cm with 2 L bag",
    "MV-CIR-PED": "Paediatric anaesthesia breathing system 150 cm with 1 L bag", "MV-FIL-HME": "Adult HME bacterial/viral filter",
    "MV-MAS-O2A": "Adult oxygen mask with 2 m tubing", "MV-PAL-2L": "Reservoir bag 2 L, latex-free",
}


def item_name(item, lang=None):
    a = ART[item]
    lang = lang or MFR_LANG[a["fabbricante"]]
    return FOREIGN_NAME.get(item, a["descrizione"]) if lang != "it" else a["descrizione"]


def basic_udi(item):
    """Basic UDI-DI of the group of an item (GS1 prefix + model + check characters), stable per group."""
    a = ART[item]
    g = grp(item)
    pref = a["udi_di"][1:8]
    r = R("budi", g)
    return f"{pref}{g[:3]}{r.randint(100, 999)}{'ABCDEFGHJKLMNPQRSTUVWXYZ'[r.randint(0, 23)]}{r.randint(0, 9)}"


def mfr_addr(code):
    s = SUP[code]
    country = {"IT": "Italia", "DE": "Deutschland", "IE": "Ireland", "DK": "Denmark"}[s["paese"]]
    return f"{s['indirizzo']}, {s['cap']} {s['citta']}, {country}"


def items_of(cert_or_doc):
    return cert_or_doc["articoli"].split("|")


def pdf(story, **kw):
    return D.pdf_bytes(story, **kw)


def save(path, data):
    D.write_bytes(path, data)
    return path


def S(base=8.5, font="Helvetica"):
    return D.styles(base, font)


def Pp(text, style="n", St=None, markup=False):
    return D.P(text, style, St, markup)


# ------------------------------------------------------------------ notified-body certificates
NB_LOOK = {
    "NB1": dict(color="#1F4E79", addr="Via Gaetano Crespi 26, 20134 Milano (MI), Italia", tel="+39 02 4870 1150",
                web="www.certimed-europa.it", signer=("Ing. Roberto Galimberti", "Direttore Tecnico / Technical Director")),
    "NB2": dict(color="#7A1F1F", addr="Spaldingstraße 160, 20097 Hamburg, Deutschland", tel="+49 40 2286 4400",
                web="www.pruefstelle-mp-nord.de", signer=("Dr.-Ing. Jörg Lüdemann", "Leiter der Zertifizierungsstelle / Head of Certification Body")),
    "NB3": dict(color="#1D5E3A", addr="Raheen Business Park, Limerick V94 KX2P, Ireland", tel="+353 61 498 220",
                web="www.shannon-nb.ie", signer=("Dr. Siobhán Kearney", "Certification Manager")),
}


def _nb_header(nb_id):
    nb, look = NB[nb_id], NB_LOOK[nb_id]

    def on_page(c, doc):
        w, h = D.A4
        c.setFillColor(D.colors.HexColor(look["color"]))
        c.rect(0, h - 28 * mm, w, 28 * mm, stroke=0, fill=1)
        c.setFillColor(D.colors.white)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(18 * mm, h - 14 * mm, D.safe(nb["nome"]))
        c.setFont("Helvetica", 7.5)
        c.drawString(18 * mm, h - 19.5 * mm, D.safe(f"Notified Body {nb['numero']} - {look['addr']}"))
        c.drawString(18 * mm, h - 23.5 * mm, D.safe(f"Tel. {look['tel']} - {look['web']}"))
        c.setFont("Helvetica-Bold", 22)
        c.drawRightString(w - 18 * mm, h - 17 * mm, nb["numero"])
        c.setFont("Helvetica", 6)
        c.drawRightString(w - 18 * mm, h - 22 * mm, "NB No.")
        c.setFillColor(D.colors.HexColor("#555555"))
        c.setFont("Helvetica", 6)
        c.drawString(18 * mm, 12 * mm, D.safe(
            f"{nb['nome']} - This certificate remains property of the Notified Body and is valid only together with all its pages. "
            f"Validity can be checked in EUDAMED."))
    return on_page


def _cert_texts(c):
    """Labels per notified body (bilingual where the body is)."""
    nb = c["organismo"]
    if nb == "NB1":
        return dict(title=("CERTIFICATO UE", "EU CERTIFICATE") if c["regolamento"] == "MDR" else ("CERTIFICATO CE", "EC CERTIFICATE"),
                    lab=lambda it, en: f"{it} / {en}", lang="it/en")
    if nb == "NB2":
        return dict(title=("EU-BESCHEINIGUNG", "EU CERTIFICATE") if c["regolamento"] == "MDR" else ("EG-ZERTIFIKAT", "EC CERTIFICATE"),
                    lab=lambda de, en: f"{de} / {en}", lang="de/en")
    return dict(title=("EU CERTIFICATE", "") if c["regolamento"] == "MDR" else ("EC CERTIFICATE", ""),
                lab=lambda _x, en: en, lang="en")


_LAB = {  # (italian, german, english)
    "no": ("Certificato n.", "Bescheinigung Nr.", "Certificate No."),
    "mfr": ("Fabbricante", "Hersteller", "Manufacturer"),
    "srn": ("SRN", "SRN", "SRN"),
    "scope": ("Campo di applicazione", "Geltungsbereich", "Scope of certification"),
    "proc": ("Procedura di valutazione della conformità", "Konformitätsbewertungsverfahren", "Conformity assessment procedure"),
    "issue": ("Data di emissione", "Ausstellungsdatum", "Date of issue"),
    "first": ("Prima emissione", "Erstausstellung", "First issued"),
    "valid": ("Valido fino al", "Gültig bis", "Valid until"),
    "site": ("Siti", "Standorte", "Sites"),
}


def _lab(key, c):
    it, de, en = _LAB[key]
    nb = c["organismo"]
    return f"{it} / {en}" if nb == "NB1" else (f"{de} / {en}" if nb == "NB2" else en)


def _proc_text(c):
    if c["regolamento"] == "MDR":
        base = "Regulation (EU) 2017/745 on medical devices (MDR), " + c["tipo"].split("(", 1)[-1].rstrip(")")
        if c["organismo"] == "NB1":
            return "Regolamento (UE) 2017/745 (MDR), " + c["tipo"].split("(", 1)[-1].rstrip(")").replace("Annex", "Allegato").replace(
                "Chapter", "Capo").replace("and", "e") + "\n" + base
        if c["organismo"] == "NB2":
            return "Verordnung (EU) 2017/745 über Medizinprodukte (MDR), " + c["tipo"].split("(", 1)[-1].rstrip(")").replace(
                "Annex", "Anhang").replace("Chapter", "Kapitel").replace("and", "und") + "\n" + base
        return base
    if c["organismo"] == "NB1":
        return ("Direttiva 93/42/CEE concernente i dispositivi medici, Allegato II (escluso il punto 4) - sistema completo di "
                "garanzia della qualità\nCouncil Directive 93/42/EEC concerning medical devices, Annex II excluding section 4 - "
                "full quality assurance system")
    return "Council Directive 93/42/EEC concerning medical devices, Annex V - production quality assurance"


def _first_issue(c):
    r = R("firstissue", c["id"])
    e = dd(c["emesso"])
    return e if c["regolamento"] == "MDR" else dt.date(2009 + r.randint(0, 6), e.month, min(e.day, 28))


def cert_story(cid):
    c = CERT[cid]
    St = S(8.6)
    tx = _cert_texts(c)
    look = NB_LOOK[c["organismo"]]
    sup = SUP[c["fabbricante"]]
    story = []
    t1, t2 = tx["title"]
    story.append(Pp(t1, "h1", St))
    if t2:
        story.append(Pp(t2, "h2", St))
    story.append(Spacer(1, 3 * mm))
    mfr_name = sup["ragione_sociale"] if c["fabbricante"] != "M07" else HAVERFORD_LEGAL[0]
    mfr_ad = mfr_addr(c["fabbricante"]) if c["fabbricante"] != "M07" else HAVERFORD_LEGAL[1]
    kv = [(_lab("no", c), c["numero"]), (_lab("mfr", c), f"{mfr_name}\n{mfr_ad}"), (_lab("srn", c), SRN[c["fabbricante"]])]
    if c["fabbricante"] == "M07":
        kv.append(("Authorised representative (EU)", "Haverford Surgical Europe Ltd, Unit 4, Ringaskiddy Business Park, Ringaskiddy, Co. Cork, P43 X2Y7, Ireland"))
    kv += [(_lab("proc", c), _proc_text(c)), (_lab("first", c), d_it(_first_issue(c))),
           (_lab("issue", c), d_it(c["emesso"])), (_lab("valid", c), d_it(c["scadenza"]))]
    story.append(D.kv_table(kv, [52 * mm, 120 * mm], font_size=8.6, S=St))
    story.append(Spacer(1, 4 * mm))
    intro = {
        "NB1": ("L'Organismo Notificato certifica che il fabbricante sopra indicato ha implementato un sistema di gestione della qualità "
                "che è stato valutato e trovato conforme ai requisiti della normativa indicata, per la progettazione, la fabbricazione "
                "e il controllo finale dei dispositivi elencati nel campo di applicazione. / The Notified Body hereby certifies that the "
                "manufacturer named above has implemented a quality management system which has been assessed and found to comply "
                "with the requirements listed, for the design, manufacture and final inspection of the devices listed in the scope."),
        "NB2": ("Die Benannte Stelle bescheinigt hiermit, dass der oben genannte Hersteller ein Qualitätsmanagementsystem eingeführt hat, "
                "das bewertet wurde und die Anforderungen der genannten Rechtsvorschrift erfüllt. / The Notified Body hereby certifies "
                "that the manufacturer named above has implemented a quality management system that has been assessed and meets the "
                "requirements of the legislation stated."),
        "NB3": ("Shannon Notified Body Ltd hereby certifies that the manufacturer named above has established and applies a quality "
                "management system which has been audited and found to meet the requirements of the legislation stated above, "
                "subject to periodic surveillance."),
    }[c["organismo"]]
    story.append(Pp(intro, "j", St))
    story.append(Spacer(1, 3 * mm))
    story.append(Pp(_lab("scope", c), "h3", St))
    hdr = {"NB1": ["Gruppo / Device group", "REF", "Classe / Class", "Basic UDI-DI"],
           "NB2": ["Produktgruppe / Device group", "REF", "Klasse / Class", "Basic UDI-DI"],
           "NB3": ["Device group", "REF", "Class", "Basic UDI-DI"]}[c["organismo"]]
    rows = [hdr]
    for it in items_of(c):
        a = ART[it]
        name = item_name(it, "en" if c["organismo"] == "NB3" else ("de" if c["organismo"] == "NB2" else "it"))
        cls = a["classe"] + ("s" if a["classe"] == "I" and a["sterile"] == "true" else "")
        rows.append([name, a["ref"], cls, basic_udi(it) if c["regolamento"] == "MDR" else "n/a (MDD)"])
    story.append(D.table(rows, [80 * mm, 28 * mm, 18 * mm, 46 * mm], font_size=7.6, S=St))
    story.append(Spacer(1, 3 * mm))
    sites = {
        "M01": "Strada Agazzana 112, 29122 Piacenza (PC), Italia - design, manufacture, sterilisation release",
        "M02": "Via Giacomo Brodolini 7, 41037 Mirandola (MO), Italia - design, machining, cleaning, packaging",
        "M03": "Via per Concordia 51, 41037 Mirandola (MO), Italia - moulding, assembly, packaging",
        "M04": "Gewerbestraße 18, 24539 Neumünster - Konfektionierung, Verpackung; Sterilisation durch Unterauftragnehmer",
        "M05": "Hermann-Mitsch-Straße 9, 79108 Freiburg im Breisgau - Entwicklung, Herstellung, Verpackung",
        "M07": "22 Kirkstall Road, Leeds LS3 1JN, United Kingdom - design, manufacture; sterilisation by subcontractor",
        "M08": "Industrivej 21, 8660 Skanderborg, Denmark - design, extrusion, assembly, packaging",
    }[c["fabbricante"]]
    story.append(D.kv_table([(_lab("site", c), sites)], [52 * mm, 120 * mm], font_size=8, S=St))
    story.append(Spacer(1, 6 * mm))
    place = {"NB1": "Milano", "NB2": "Hamburg", "NB3": "Limerick"}[c["organismo"]]
    sig = D.Signature(("nb", cid), w=48 * mm)
    story.append(D.table([[f"{place}, {d_it(c['emesso'])}", ""], [sig, ""],
                          [f"{look['signer'][0]}\n{look['signer'][1]}", ""]], [80 * mm, 92 * mm], header=False, grid=False, S=St))
    story.append(PageBreak())
    # page 2: conditions and annex
    cond_title = {"NB1": "Condizioni di validità / Conditions of validity", "NB2": "Bedingungen / Conditions",
                  "NB3": "Conditions of validity"}[c["organismo"]]
    story.append(Pp(cond_title, "h2", St))
    conds_en = [
        "This certificate is valid only in conjunction with the certification agreement and the current version of the scope listed above.",
        "The validity of this certificate is subject to satisfactory results of the annual surveillance audits and of unannounced audits "
        "carried out at least once every five years.",
        "The manufacturer shall inform the Notified Body of any plan for substantial changes to the quality management system or to the "
        "devices covered, and of any field safety corrective action concerning them.",
        "The certificate may be suspended, restricted or withdrawn if the requirements are no longer met. The current status is published in EUDAMED.",
        "The expiry date of this certificate is the date shown on page 1. Renewal requires a re-certification audit and a positive decision "
        "before the expiry date.",
    ]
    if c["regolamento"] != "MDR":
        conds_en[3] = "The certificate may be suspended or withdrawn if the requirements of Directive 93/42/EEC are no longer met."
    conds_it = [
        "Il presente certificato è valido solo unitamente al contratto di certificazione e alla versione corrente del campo di applicazione.",
        "La validità è subordinata all'esito positivo degli audit annuali di sorveglianza e degli audit senza preavviso.",
        "Il fabbricante deve informare l'Organismo Notificato di ogni modifica sostanziale prevista e di ogni azione correttiva di sicurezza.",
        "Il certificato può essere sospeso, limitato o ritirato qualora i requisiti non siano più soddisfatti.",
        "La scadenza è quella indicata a pagina 1. Il rinnovo richiede un audit di ricertificazione e una decisione positiva prima della scadenza.",
    ]
    conds_de = [
        "Diese Bescheinigung gilt nur in Verbindung mit dem Zertifizierungsvertrag und dem aktuellen Geltungsbereich.",
        "Die Gültigkeit setzt erfolgreiche jährliche Überwachungsaudits und unangekündigte Audits voraus.",
        "Der Hersteller informiert die Benannte Stelle über geplante wesentliche Änderungen und über Sicherheitskorrekturmaßnahmen im Feld.",
        "Die Bescheinigung kann ausgesetzt, eingeschränkt oder zurückgezogen werden, wenn die Anforderungen nicht mehr erfüllt sind.",
        "Das Ablaufdatum ist auf Seite 1 angegeben. Die Verlängerung erfordert ein Rezertifizierungsaudit vor Ablauf.",
    ]
    loc = {"NB1": conds_it, "NB2": conds_de, "NB3": None}[c["organismo"]]
    for i, t in enumerate(conds_en):
        story.append(Pp(f"{i + 1}. " + (loc[i] + " / " if loc else "") + t, "j", St))
    story.append(Spacer(1, 3 * mm))
    story.append(Pp({"NB1": "Norme armonizzate e documenti di riferimento / Standards", "NB2": "Normen / Standards",
                     "NB3": "Standards and common specifications"}[c["organismo"]], "h3", St))
    stds = ["EN ISO 13485:2016 + A11:2021", "EN ISO 14971:2019 + A11:2021"]
    for g in sorted({grp(i) for i in items_of(c)}):
        stds += [s for s in GROUP[g][4] if s not in stds]
    story.append(Pp("; ".join(stds), "n", St))
    story.append(Spacer(1, 3 * mm))
    note = c["nota"].split(";")[0] if "CME-MDR-2981-0413" in c["nota"] else ""
    if note:
        story.append(Pp("Certificato collegato / Related certificate: EU technical documentation assessment certificate "
                        "CME-MDR-2981-0413 (Annex IX, Chapter II), same validity.", "n", St))
    story.append(Spacer(1, 3 * mm))
    story.append(Pp(f"Audit report reference: {c['numero'].split('-')[0]}-AR-{R('ar', cid).randint(20000, 29999)} · "
                    f"Decision no. {R('dec', cid).randint(1000, 9999)}/{dd(c['emesso']).year}", "s", St))
    return story


CERT_FILENAME = {
    "CRT-01": "CE_cert_0412_Valtrebbia_CVC.pdf", "CRT-02": "Certificato MDR 0588 Valtrebbia aghi cannula e set infusione.pdf",
    "CRT-03": "Orthelia certificato MDR viti CME-MDR-2981-0291.pdf", "CRT-04": "Orthelia - certificato placche 0517 (2024).pdf",
    "CRT-05": "CERT CE 1093 Arnoldi siringhe aghi MDD scan.pdf", "CRT-06": "Zertifikat PMN-MDR-2874-3317.pdf",
    "CRT-07": "Kessler_EU-Bescheinigung_2950_2024.pdf", "CRT-08": "HSL_EU_certificate_SNB-MDR-2917-00731.pdf",
    "CRT-09": "Nordhavn EC cert 00218.pdf", "CRT-10": "Nordhavn MDR certificate SNB-MDR-2917-01164 (new Aug 2026).pdf",
}
CERT_SCANNED = {"CRT-05"}


def cert_pdf_bytes(cid):
    c = CERT[cid]
    return pdf(cert_story(cid), title=c["numero"], author=NB[c["organismo"]]["nome"], creator="Certificate Management System",
               on_page=_nb_header(c["organismo"]), margins=(18, 18, 36, 20), page_numbers="Page {p} of {n}")


# ------------------------------------------------------------------ Arnoldi: extension under Reg. (EU) 2023/607
def proroga_story():
    St = S(9.2, "Times")
    c = CERT["CRT-05"]
    sup = SUP["M03"]
    st = [Spacer(1, 2 * mm), Pp(f"Milano, {d_it('2024-03-14')}", "r", St), Spacer(1, 3 * mm),
          Pp(f"Prot. n. CME/REG/{R('prot').randint(1200, 1499)}/2024", "n", St), Spacer(1, 4 * mm),
          Pp(f"Spett.le\n{sup['ragione_sociale']}\n{sup['indirizzo']}\n{sup['cap']} {sup['citta']} (MO)\n"
             f"c.a. {sup['qualita']}", "n", St), Spacer(1, 6 * mm),
          Pp("Oggetto: Lettera di conferma ai sensi dell'art. 120, paragrafo 2, del Regolamento (UE) 2017/745, come modificato "
             f"dal Regolamento (UE) 2023/607 - Certificato CE n. {c['numero']}", "b", St), Spacer(1, 4 * mm)]
    paras = [
        "Gentili Signori,",
        f"con riferimento al certificato CE n. {c['numero']}, rilasciato da questo Organismo Notificato (n. 2981) ai sensi della "
        f"Direttiva 93/42/CEE, Allegato II (escluso il punto 4), in data {d_it(c['emesso'])} e con scadenza originaria "
        f"{d_it(c['scadenza'])}, per i dispositivi della famiglia «siringhe ipodermiche monouso, aghi ipodermici, rubinetti e "
        "prolunghe per infusione» (classe IIa), Vi confermiamo quanto segue.",
        "1. In data 21/11/2023 il fabbricante ha presentato a questo Organismo Notificato domanda formale di valutazione della "
        "conformità ai sensi dell'Allegato IX del Regolamento (UE) 2017/745 per i dispositivi coperti dal certificato sopra "
        "indicato e per i dispositivi destinati a sostituirli (rif. domanda CME-APP-2023-0877).",
        "2. In data 29/02/2024 il fabbricante e questo Organismo Notificato hanno sottoscritto l'accordo scritto previsto "
        "dall'art. 120, paragrafo 3-quater, lettera e), del Regolamento (UE) 2017/745.",
        "3. Il fabbricante ha dichiarato di aver istituito un sistema di gestione della qualità conforme all'art. 10, paragrafo 9, "
        "del Regolamento e che i dispositivi continuano a essere conformi alla Direttiva 93/42/CEE e non sono oggetto di "
        "modifiche significative della progettazione o della destinazione d'uso.",
        "Alla luce di quanto sopra, e fermo restando il rispetto delle condizioni di cui all'art. 120, paragrafo 3-quater, del "
        "Regolamento (UE) 2017/745, il certificato sopra indicato, scaduto dopo il 20 marzo 2023, si considera valido fino al "
        "31 dicembre 2028 per i dispositivi di classe IIa, come previsto dall'art. 120, paragrafo 2, secondo comma, lettera b).",
        "Questo Organismo Notificato continua a svolgere l'opportuna sorveglianza ai sensi dell'art. 120, paragrafo 3-sexies. La "
        "presente lettera può essere esibita a distributori, importatori, autorità competenti e acquirenti quale prova della "
        "validità del certificato.",
        "Distinti saluti.",
    ]
    for p_ in paras:
        st.append(Pp(p_, "j", St))
    st += [Spacer(1, 6 * mm), Pp("CertiMed Europa S.r.l. - Organismo Notificato n. 2981", "n", St),
           D.Signature("proroga-arnoldi", w=46 * mm), Pp("Ing. Roberto Galimberti\nDirettore Tecnico", "n", St)]
    return st


def proroga_letter_bytes():
    return pdf(proroga_story(), title="Lettera di conferma Reg. 2023/607", author="CertiMed Europa S.r.l.",
               creator="Microsoft Word", on_page=_nb_header("NB1"), margins=(25, 22, 36, 22))


# ------------------------------------------------------------------ EU declarations of conformity
def _mfr_header(code):
    s = SUP[code]
    color = {"M01": "#005B96", "M02": "#4B4B4B", "M03": "#2E7D32", "M04": "#00507A", "M05": "#B8860B", "M06": "#6A1B9A",
             "M07": "#8B0000", "M08": "#00695C"}[code]
    name = s["ragione_sociale"] if code != "M07" else "Haverford Surgical"

    def on_page(c, doc):
        w, h = D.A4
        c.setFillColor(D.colors.HexColor(color))
        c.setFont("Helvetica-Bold", 14)
        c.drawString(20 * mm, h - 17 * mm, D.safe(name))
        c.setFont("Helvetica", 7)
        c.setFillColor(D.colors.HexColor("#444444"))
        c.drawString(20 * mm, h - 22 * mm, D.safe(mfr_addr(code) if code != "M07" else HAVERFORD_LEGAL[1]))
        c.drawString(20 * mm, h - 26 * mm, D.safe(f"VAT {s['partita_iva']} - www.{s['email_dominio']}"))
        c.setStrokeColor(D.colors.HexColor(color))
        c.setLineWidth(1.2)
        c.line(20 * mm, h - 28.5 * mm, w - 20 * mm, h - 28.5 * mm)
    return on_page


_DOC_L = {
    "it": dict(title="DICHIARAZIONE DI CONFORMITÀ UE", sub="ai sensi dell'Allegato IV del Regolamento (UE) 2017/745",
               mfr="Fabbricante", srn="Numero di registrazione unico (SRN)", resp="La presente dichiarazione di conformità è "
               "rilasciata sotto la responsabilità esclusiva del fabbricante.", dev="Dispositivi oggetto della dichiarazione",
               cls="Classe di rischio", rule="Regola di classificazione", proc="Procedura di valutazione della conformità",
               nb="Organismo notificato", cert="Certificato", std="Norme armonizzate / specifiche comuni applicate",
               decl="Il fabbricante dichiara che i dispositivi sopra elencati sono conformi alle disposizioni applicabili del "
               "Regolamento (UE) 2017/745 relativo ai dispositivi medici.", place="Luogo e data", sign="Firma",
               hdr=["Denominazione", "REF", "Basic UDI-DI", "UDI-DI"], rev="Revisione", inuse="Destinazione d'uso"),
    "de": dict(title="EU-KONFORMITÄTSERKLÄRUNG", sub="gemäß Anhang IV der Verordnung (EU) 2017/745",
               mfr="Hersteller", srn="Einmalige Registrierungsnummer (SRN)", resp="Die alleinige Verantwortung für die Ausstellung "
               "dieser Konformitätserklärung trägt der Hersteller.", dev="Gegenstand der Erklärung", cls="Risikoklasse",
               rule="Klassifizierungsregel", proc="Konformitätsbewertungsverfahren", nb="Benannte Stelle", cert="Bescheinigung",
               std="Angewandte harmonisierte Normen / gemeinsame Spezifikationen",
               decl="Der Hersteller erklärt, dass die oben genannten Produkte den einschlägigen Bestimmungen der Verordnung (EU) "
               "2017/745 über Medizinprodukte entsprechen.", place="Ort und Datum", sign="Unterschrift",
               hdr=["Produktbezeichnung", "REF", "Basic UDI-DI", "UDI-DI"], rev="Revision", inuse="Zweckbestimmung"),
    "en": dict(title="EU DECLARATION OF CONFORMITY", sub="in accordance with Annex IV of Regulation (EU) 2017/745",
               mfr="Manufacturer", srn="Single registration number (SRN)", resp="This declaration of conformity is issued under the "
               "sole responsibility of the manufacturer.", dev="Devices covered by this declaration", cls="Risk class",
               rule="Classification rule", proc="Conformity assessment route", nb="Notified body", cert="Certificate",
               std="Harmonised standards / common specifications applied",
               decl="The manufacturer declares that the devices listed above meet the applicable provisions of Regulation (EU) "
               "2017/745 on medical devices.", place="Place and date", sign="Signature",
               hdr=["Device name", "REF", "Basic UDI-DI", "UDI-DI"], rev="Revision", inuse="Intended purpose"),
}
INTENDED = {
    "CVC": "Accesso venoso centrale a breve termine (< 30 giorni) per infusione, prelievo e monitoraggio della pressione venosa centrale.",
    "AGC": "Accesso venoso periferico per terapia infusionale e prelievo, con dispositivo di protezione dalle punture accidentali.",
    "INF": "Somministrazione endovenosa di soluzioni per gravità o mediante pompa volumetrica.",
    "VIT": "Fissazione interna di fratture e osteotomie (osteosintesi), impianto a lungo termine.",
    "PLC": "Fissazione interna di fratture delle ossa lunghe e del radio distale in combinazione con viti dedicate.",
    "SIR": "Iniezione e aspirazione di liquidi; somministrazione con pompa a siringa (50 ml).",
    "AGO": "Iniezione e aspirazione di liquidi in combinazione con siringhe luer.",
    "ACC": "Collegamento e regolazione delle linee infusionali.",
    "TEL": "Sterile Abdeckung des Patienten und des OP-Feldes zur Vermeidung der Übertragung von Erregern während chirurgischer Eingriffe.",
    "CAM": "Steriler Schutz von Patient und OP-Personal vor der Übertragung von Erregern während chirurgischer Eingriffe.",
    "MEDAG": "Behandlung exsudierender, kritisch kolonisierter oder infektionsgefährdeter chronischer und akuter Wunden.",
    "MED": "Abdeckung und Versorgung akuter und chronischer Wunden sowie postoperativer Inzisionen.",
    "GUA": "Schutz von Patient und Anwender vor Kontamination bei medizinischen Untersuchungen und Behandlungen.",
    "STA": "Resection, transection and creation of anastomoses in open and laparoscopic surgery; skin closure.",
    "CIR": "Delivery of anaesthetic gases and ventilation of adult and paediatric patients connected to an anaesthesia workstation.",
    "ACCR": "Humidification and filtration of respiratory gases; delivery of oxygen therapy; reservoir for manual ventilation.",
}


def doc_story(did):
    d = DOC[did]
    code = d["fabbricante"]
    lang = MFR_LANG[code]
    L = _DOC_L[lang]
    St = S(8.6)
    its = items_of(d)
    g = grp(its[0])
    mdd = d["regolamento"].startswith("MDD")
    st = [Pp(L["title"] if not mdd else "DICHIARAZIONE CE DI CONFORMITÀ", "h1", St),
          Pp(L["sub"] if not mdd else "ai sensi della Direttiva 93/42/CEE concernente i dispositivi medici, Allegato II", "n", St),
          Pp(f"Doc. n. DoC-{SUP[code]['ts_code'][-3:]}-{g}-{d['id'][-2:]} · {L['rev']} {d['versione']}", "s", St), Spacer(1, 4 * mm)]
    mfr_name = SUP[code]["ragione_sociale"] if code != "M07" else HAVERFORD_LEGAL[0]
    mfr_ad = mfr_addr(code) if code != "M07" else HAVERFORD_LEGAL[1]
    kv = [(L["mfr"], f"{mfr_name}\n{mfr_ad}"), (L["srn"], SRN[code])]
    if code == "M07":
        kv.append(("Authorised representative", "Haverford Surgical Europe Ltd, Unit 4, Ringaskiddy Business Park, Co. Cork, Ireland (SRN IE-AR-000004471)"))
    st.append(D.kv_table(kv, [52 * mm, 118 * mm], S=St))
    st += [Spacer(1, 3 * mm), Pp(L["resp"], "j", St), Pp(L["dev"], "h3", St)]
    rows = [L["hdr"]]
    for it in its:
        a = ART[it]
        rows.append([item_name(it), a["ref"], basic_udi(it) if not mdd else "-", a["udi_di"]])
    st.append(D.table(rows, [78 * mm, 26 * mm, 36 * mm, 30 * mm], font_size=7.6, S=St))
    cls = sorted({ART[i]["classe"] + ("s" if ART[i]["classe"] == "I" and ART[i]["sterile"] == "true" else "") for i in its})
    cert = CERT.get(d["certificato"]) if d["certificato"] else None
    if mdd:
        proc = "Allegato II (escluso il punto 4) della Direttiva 93/42/CEE - sistema completo di garanzia della qualità"
    elif code == "M06":
        proc = {"de": "Anhang II und III der Verordnung (EU) 2017/745 (Klasse I, Selbstbewertung)"}[lang]
    else:
        proc = cert["tipo"].split("(", 1)[-1].rstrip(")")
        proc = {"it": "Regolamento (UE) 2017/745, " + proc.replace("Annex", "Allegato").replace("Chapter", "Capo").replace("and", "e"),
                "de": "Verordnung (EU) 2017/745, " + proc.replace("Annex", "Anhang").replace("Chapter", "Kapitel").replace("and", "und").replace("class", "Klasse"),
                "en": "Regulation (EU) 2017/745, " + proc}[lang]
    kv2 = [(L["inuse"], INTENDED[g]), (L["cls"], ", ".join(cls)), (L["rule"], GROUP[g][2]), (L["proc"], proc)]
    if cert:
        nb = NB[cert["organismo"]]
        kv2 += [(L["nb"], f"{nb['nome']}, {nb['citta']} - NB {nb['numero']}"), (L["cert"], cert["numero"])]
    elif code == "M06":
        kv2 += [("Benannte Stelle", "nicht zutreffend (Klasse I, unsteril)"),
                ("PSA-Verordnung (EU) 2016/425", "Kategorie III - EU-Baumusterprüfbescheinigung und Modul C2 (gesonderte Erklärung)")]
    st.append(Spacer(1, 3 * mm))
    st.append(D.kv_table(kv2, [52 * mm, 118 * mm], S=St))
    st += [Spacer(1, 3 * mm), Pp(L["std"], "h3", St),
           Pp("; ".join(["EN ISO 13485:2016 + A11:2021", "EN ISO 14971:2019 + A11:2021", "EN ISO 15223-1:2021",
                         "EN ISO 20417:2021"] + GROUP[g][4]), "n", St),
           Spacer(1, 3 * mm), Pp(L["decl"] if not mdd else "Il fabbricante dichiara sotto la propria esclusiva responsabilità che i "
                                 "dispositivi sopra elencati soddisfano le disposizioni della Direttiva 93/42/CEE ad essi applicabili.",
                                 "j", St), Spacer(1, 8 * mm)]
    city = {"M01": "Piacenza", "M02": "Mirandola", "M03": "Mirandola", "M04": "Neumünster", "M05": "Freiburg im Breisgau",
            "M06": "Lindau (Bodensee)", "M07": "Leeds", "M08": "Skanderborg"}[code]
    datef = {"it": d_it, "de": d_de, "en": d_en}[lang](d["data"])
    signer = SIGNER[code]
    st.append(D.table([[L["place"], L["sign"]], [f"{city}, {datef}", D.Signature(("doc", did), w=44 * mm)],
                       ["", f"{signer[0]}\n{signer[1]}"]], [80 * mm, 90 * mm], header=False, grid=False, S=St))
    return st


DOC_FILENAME = {
    "DOC-01": "DoC CVC e PICC Valtrebbia rev3.pdf", "DOC-02": "Dichiarazione conformita UE aghi cannula rev 2.pdf",
    "DOC-03": "DoC set infusione VT rev2 firmata.pdf", "DOC-04": "Orthelia DoC viti 2021.pdf",
    "DOC-05": "DoC placche ORTHELIA.pdf", "DOC-06": "Arnoldi dich CE siringhe 2019 scan.pdf",
    "DOC-07": "Arnoldi dich CE aghi rubinetti prolunghe 2019 scan.pdf", "DOC-08": "EU-Konformitaetserklaerung Abdecktuecher Steriltex.pdf",
    "DOC-09": "KE OP-Maentel Steriltex Rev2.pdf", "DOC-10": "Kessler DoC Silberschaum Hydrokolloid Alginat.pdf",
    "DOC-11": "Kessler_KE_Schaumverband_TNT_rev3.pdf", "DOC-12": "Lindauer Konformitaetserklaerung Nitril scan.pdf",
    "DOC-13": "DoC_HSL staplers rev5 signed.pdf", "DOC-14": "DoC_HSL circular and skin staplers rev5.pdf",
    "DOC-15": "Nordhavn DoC breathing systems MDR 2026.pdf", "DOC-16": "Nordhavn DoC HME masks bags MDR 2026.pdf",
}
DOC_SCANNED = {"DOC-06", "DOC-07", "DOC-12"}


def doc_pdf_bytes(did):
    d = DOC[did]
    return pdf(doc_story(did), title=D.safe(_DOC_L[MFR_LANG[d["fabbricante"]]]["title"]), author=SIGNER[d["fabbricante"]][0],
               creator="Microsoft Word", on_page=_mfr_header(d["fabbricante"]), margins=(20, 20, 34, 20))


# ------------------------------------------------------------------ the register of certificates (Elena)
REGISTER_TRAP = {"CRT-03": "2027-09-30"}  # typo in the register: the certificate says 30/09/2026


def register_rows():
    hdr = ["Codice MV", "Descrizione", "Fabbricante", "Classe", "CND", "N. repertorio", "Regolamento", "Certificato n.",
           "Organismo notificato", "Scadenza certificato", "Proroga Reg. 2023/607 fino al", "DoC (rev. / data)",
           "Verificato il", "Verificato da", "Note"]
    out_rows = [hdr]
    doc_of = {}
    for d in DOC.values():
        for it in items_of(d):
            doc_of[it] = d
    for code in sorted(ART, key=lambda c: (ART[c]["fabbricante"], c)):
        a = ART[code]
        c = cert_of_item(code, TODAY)
        r = R("reg", code)
        d = doc_of.get(code)
        doc_txt = f"rev. {d['versione']} del {d_it(d['data'])}" if d and d["presente_in_server"] == "true" else ""
        cls = a["classe"] + ("s" if a["classe"] == "I" and a["sterile"] == "true" else "")
        if c:
            exp = REGISTER_TRAP.get(c["id"], c["scadenza"])
            verified = dd(c["emesso"]) + dt.timedelta(days=r.randint(5, 40))
            if verified < dt.date(2026, 1, 1):
                verified = dt.date(2026, 1, 1) + dt.timedelta(days=r.randint(8, 60))
            if c["id"] == "CRT-10":
                verified = dt.date(2026, 8, 6)
            note = {"CRT-05": "Certificato MDD - lettera ON del 14/03/2024 (Reg. 2023/607)", "CRT-10": "Nuovo certificato MDR, sostituisce SNB-CE-2917-00218",
                    "CRT-08": "Fabbricante UK - mandatario UE Haverford Surgical Europe Ltd"}.get(c["id"], "")
            out_rows.append([code, a["descrizione"], SUP[a["fabbricante"]]["nickname"], cls, a["cnd"], a["repertorio"],
                             "MDR" if c["regolamento"] == "MDR" else "MDD 93/42", c["numero"], f"{NB[c['organismo']]['nome']} ({NB[c['organismo']]['numero']})",
                             dd(exp), dd(c["proroga_fino"]) if c["proroga_fino"] else None, doc_txt, verified,
                             "E. Marino" if r.random() < 0.7 else "F. Nanni", note])
        else:
            out_rows.append([code, a["descrizione"], SUP[a["fabbricante"]]["nickname"], cls, a["cnd"], a["repertorio"], "MDR",
                             "non richiesto (classe I non sterile)", "-", None, None, doc_txt, dt.date(2026, 2, 12), "F. Nanni",
                             "Anche DPI cat. III (Reg. 2016/425)"])
    return out_rows


def write_register(base):
    path = os.path.join(base, "Registro certificati CE-MDR.xlsx")
    rows_ = register_rows()
    D.xlsx(path, [{"name": "Registro", "rows": rows_, "autofilter": True, "widths": {"B": 48, "I": 34, "O": 40}},
                  {"name": "Legenda", "rows": [["Campo", "Significato"], ["Scadenza certificato", "Data di scadenza riportata sul certificato dell'ON"],
                                               ["Verificato il", "Data dell'ultima verifica documentale (art. 14 MDR)"],
                                               ["Classe Is", "Classe I sterile"], ["Aggiornare", "a ogni nuovo certificato o rinnovo"]]}],
           creator="Elena Marino", when=dt.datetime(2026, 11, 27, 17, 42))
    REG.add("qualita", path, tipo="registro_certificati", riferimento="", data="2026-11-27", lingua="it", scansionato=False,
            trampa="CRT-03 shown as expiring 30/09/2027 (certificate: 30/09/2026)")
    return 1


# ------------------------------------------------------------------ FSCA (Valtrebbia) and recall (Kessler)
def _fsca_lots(f, rev):
    lots = f["lotti"].split("|")
    return lots[:1] if rev == 0 else lots


def fsca_notice_story(fsca_id="FSCA-VT-2026-07", rev=1):
    f = FSCA[fsca_id]
    St = S(8.8)
    item = f["articoli"].split("|")[0]
    a = ART[item]
    lots = _fsca_lots(f, rev)
    st = [Pp("AVVISO DI SICUREZZA URGENTE", "h1", St), Pp("Field Safety Notice (FSN) - Azione correttiva di sicurezza (FSCA)", "h3", St),
          Spacer(1, 2 * mm),
          D.kv_table([("Riferimento FSCA", f["id"]), ("Data", d_it(f["data"])), ("Prodotto", a["descrizione"]),
                      ("Codice prodotto (REF)", a["ref"]), ("UDI-DI", a["udi_di"]), ("Basic UDI-DI", basic_udi(item)),
                      ("Classe di rischio", a["classe"] + " - Regolamento (UE) 2017/745"),
                      ("Destinatari", "Distributori, Direzioni sanitarie, Farmacie ospedaliere, Responsabili vigilanza dispositivi medici"),
                      ("Tipo di azione", "Avviso / quarantena e restituzione dei lotti indicati")],
                     [48 * mm, 122 * mm], S=St), Spacer(1, 3 * mm),
          Pp("1. Informazioni sui dispositivi interessati", "h3", St)]
    rows = [["REF", "Lotto", "Data di produzione", "Data di scadenza"]]
    for l in lots:
        rows.append([a["ref"], l, d_it(LOT[l]["data_produzione"]), d_it(LOT[l]["scadenza"])])
    st.append(D.table(rows, [40 * mm, 40 * mm, 45 * mm, 45 * mm], font_size=8, S=St))
    st += [Pp("Nessun altro lotto del codice sopra indicato è interessato dalla presente azione.", "n", St), Spacer(1, 2 * mm),
           Pp("2. Descrizione del problema", "h3", St),
           Pp("Valtrebbia Biomedica S.p.A. ha ricevuto segnalazioni relative a una " + f["motivo"][0].lower() + f["motivo"][1:] +
              ". Le analisi condotte sui campioni di ritorno hanno evidenziato, in una parte del materiale di produzione del filo "
              "guida in nitinol con punta a J (0,032\"), un diametro esterno al limite superiore della tolleranza, che può aumentare "
              "l'attrito all'interno dell'ago introduttore. Non sono stati segnalati danni gravi ai pazienti.", "j", St),
           Pp("3. Rischio per la salute", "h3", St),
           Pp("Nel caso peggiore il clinico deve sostituire il kit e ripetere la puntura venosa, con un prolungamento della "
              "procedura di inserimento e un possibile aumento del rischio di complicanze correlate alla puntura (ematoma, "
              "puntura arteriosa accidentale). La probabilità di danno grave è stimata come remota.", "j", St),
           Pp("4. Azioni richieste agli utilizzatori e ai distributori", "h3", St)]
    for i, t in enumerate([
        "Identificare immediatamente tutte le unità dei lotti sopra indicati presenti nelle proprie giacenze e nei reparti.",
        "Mettere in quarantena le unità non utilizzate e non utilizzarle per nuove procedure.",
        "I distributori devono trasmettere il presente avviso, senza ritardo, a tutti i clienti che hanno ricevuto i lotti "
        "interessati e conservare evidenza della trasmissione.",
        "Compilare e restituire il modulo di riscontro allegato entro il 30/10/2026, anche in assenza di giacenze.",
        "Le unità in quarantena saranno ritirate e sostituite gratuitamente da Valtrebbia Biomedica S.p.A. tramite il distributore.",
    ], 1):
        st.append(Pp(f"{i}. {t}", "n", St))
    st += [Pp("5. Trasmissione dell'avviso", "h3", St),
           Pp("Il presente avviso deve essere portato a conoscenza di tutto il personale che utilizza il dispositivo e di "
              "qualsiasi organizzazione alla quale i dispositivi interessati siano stati trasferiti. L'Autorità competente "
              "(Ministero della Salute - Direzione generale dei dispositivi medici e del servizio farmaceutico, Ufficio V - "
              "Vigilanza) è stata informata della presente azione.", "j", St),
           Pp("6. Contatti", "h3", St),
           Pp("Regulatory Affairs - Valtrebbia Biomedica S.p.A., Strada Agazzana 112, 29122 Piacenza. Tel. +39 0523 418 220, "
              "vigilanza@valtrebbia-biomedica.it, PEC valtrebbia@pec.valtrebbia-biomedica.it", "n", St), Spacer(1, 3 * mm),
           Pp("Cronologia delle revisioni", "h3", St)]
    revs = [["Rev.", "Data", "Descrizione"], ["0", d_it(f["data"]), "Prima emissione"]]
    if rev >= 1:
        revs.append(["1", d_it(f["data"]), "Integrazione elenco lotti (paragrafo 1)"])
    st.append(D.table(revs, [15 * mm, 30 * mm, 125 * mm], font_size=8, S=St))
    st += [Spacer(1, 5 * mm), Pp(f"Piacenza, {d_it(f['data'])}", "n", St), D.Signature(("fsn", rev), w=42 * mm),
           Pp("Dott.ssa Marta Silvestri\nRegulatory Affairs Manager - Persona responsabile del rispetto della normativa (art. 15 MDR)", "n", St),
           PageBreak()]
    st += reply_form_story(fsca_id, rev, St)
    return st


def reply_form_story(fsca_id="FSCA-VT-2026-07", rev=1, St=None):
    f = FSCA[fsca_id]
    St = St or S(8.8)
    item = f["articoli"].split("|")[0]
    a = ART[item]
    st = [Pp("MODULO DI RISCONTRO", "h1", St), Pp(f"Avviso di sicurezza {f['id']} - {a['descrizione']} (REF {a['ref']})", "b", St),
          Spacer(1, 2 * mm), Pp("Da restituire compilato entro il 30/10/2026 a vigilanza@valtrebbia-biomedica.it oppure al proprio "
                                 "distributore.", "n", St), Spacer(1, 4 * mm),
          D.kv_table([("Struttura / Distributore", "_" * 60), ("Indirizzo", "_" * 60), ("Referente", "_" * 60),
                      ("Telefono / e-mail", "_" * 60)], [48 * mm, 122 * mm], S=St), Spacer(1, 4 * mm)]
    rows = [["Lotto", "Quantità ricevuta", "Quantità in giacenza", "Quantità messa in quarantena", "Quantità già utilizzata"]]
    for l in _fsca_lots(f, rev):
        rows.append([l, "", "", "", ""])
    rows.append(["", "", "", "", ""])
    st.append(D.table(rows, [30 * mm, 35 * mm, 35 * mm, 40 * mm, 30 * mm], font_size=8, S=St))
    st += [Spacer(1, 4 * mm)]
    for t in ["[ ] Confermo di aver ricevuto e letto l'avviso di sicurezza.",
              "[ ] Confermo di aver identificato e messo in quarantena le unità dei lotti interessati.",
              "[ ] Non sono presenti giacenze dei lotti interessati.",
              "[ ] (Distributori) Confermo di aver trasmesso l'avviso a tutti i clienti che hanno ricevuto i lotti interessati."]:
        st.append(Pp(t, "n", St))
    st += [Spacer(1, 8 * mm), Pp("Data ____________________        Firma e timbro ______________________________", "n", St)]
    return st


def _valtrebbia_header():
    return _mfr_header("M01")


def fsca_notice_bytes(fsca_id="FSCA-VT-2026-07", rev=1):
    return pdf(fsca_notice_story(fsca_id, rev), title=f"Avviso di sicurezza {fsca_id} rev {rev}", author="Valtrebbia Biomedica S.p.A.",
               creator="Microsoft Word", on_page=_mfr_header("M01"), margins=(20, 20, 34, 20), page_numbers="Pag. {p} di {n}")


def fsca_reply_form_bytes(fsca_id="FSCA-VT-2026-07", rev=1):
    return pdf(reply_form_story(fsca_id, rev), title="Modulo di riscontro", author="Valtrebbia Biomedica S.p.A.",
               creator="Microsoft Word", on_page=_mfr_header("M01"), margins=(20, 20, 34, 20))


def recall_story(lang="de"):
    f = FSCA["RICH-KW-2026-03"]
    St = S(8.8)
    item = f["articoli"].split("|")[0]
    a = ART[item]
    lot = f["lotti"]
    L = LOT[lot]
    if lang == "de":
        st = [Pp("DRINGENDE SICHERHEITSINFORMATION", "h1", St), Pp("Freiwilliger Rückruf einer Charge", "h2", St),
              D.kv_table([("Referenz", f["id"]), ("Datum", d_de(f["data"])), ("Produkt", FOREIGN_NAME[item]),
                          ("Artikelnummer (REF)", a["ref"]), ("UDI-DI", a["udi_di"]), ("Charge", lot),
                          ("Herstellungsdatum", d_de(L["data_produzione"])), ("Verfallsdatum", d_de(L["scadenza"])),
                          ("Klasse", a["classe"] + " (Verordnung (EU) 2017/745)")], [48 * mm, 122 * mm], S=St), Spacer(1, 3 * mm)]
        paras = [("Sehr geehrte Damen und Herren,", ""),
                 ("Beschreibung", "Bei einer routinemäßigen Prüfung von Rückstellmustern wurde bei einem Teil der Beutel der oben "
                  "genannten Charge eine unvollständige Siegelnaht festgestellt. Die Sterilität dieser Einheiten kann daher nicht "
                  "gewährleistet werden. Andere Chargen sind nicht betroffen."),
                 ("Risiko", "Die Anwendung einer nicht sterilen Wundauflage kann zu einer lokalen Wundinfektion führen. Bisher "
                  "liegen keine Meldungen über Zwischenfälle vor."),
                 ("Erforderliche Maßnahmen", "1. Stellen Sie die Verwendung der betroffenen Charge sofort ein. 2. Sperren Sie alle "
                  "vorhandenen Einheiten und senden Sie sie an Ihren Händler bzw. an uns zurück. 3. Händler: Leiten Sie diese "
                  "Information unverzüglich an alle Kunden weiter, die die Charge erhalten haben, und dokumentieren Sie die "
                  "Weiterleitung. 4. Senden Sie das Rückmeldeformular bis zum 20.11.2026 zurück."),
                 ("Gutschrift", "Zurückgesandte Einheiten werden vollständig gutgeschrieben bzw. ersetzt."),
                 ("Behörden", "Die zuständige Behörde (BfArM) wurde über diese Maßnahme informiert.")]
        for h, t in paras:
            if t:
                st += [Pp(h, "h3", St), Pp(t, "j", St)]
            else:
                st.append(Pp(h, "n", St))
        st += [Spacer(1, 6 * mm), Pp(f"Freiburg im Breisgau, {d_de(f['data'])}", "n", St), D.Signature("recall-de", w=42 * mm),
               Pp("Michael Brugger\nQualitätsmanagementbeauftragter / Verantwortliche Person (Art. 15 MDR)", "n", St)]
        return st
    st = [Pp("Traduzione in lingua italiana a cura del fabbricante", "s", St),
          Pp("INFORMAZIONE URGENTE DI SICUREZZA", "h1", St), Pp("Richiamo volontario di un lotto", "h2", St),
          D.kv_table([("Riferimento", f["id"]), ("Data", d_it(f["data"])), ("Prodotto", a["descrizione"]),
                      ("Codice (REF)", a["ref"]), ("UDI-DI", a["udi_di"]), ("Lotto", lot),
                      ("Data di produzione", d_it(L["data_produzione"])), ("Data di scadenza", d_it(L["scadenza"])),
                      ("Classe", a["classe"] + " (Regolamento (UE) 2017/745)")], [48 * mm, 122 * mm], S=St), Spacer(1, 3 * mm)]
    paras = [("Gentili Signore e Signori,", ""),
             ("Descrizione", "Nel corso di un controllo di routine sui campioni di riserva è stata rilevata, in una parte delle "
              "buste del lotto sopra indicato, una saldatura incompleta. La sterilità di tali unità non può pertanto essere "
              "garantita. Altri lotti non sono interessati."),
             ("Rischio", "L'utilizzo di una medicazione non sterile può causare un'infezione locale della ferita. Ad oggi non sono "
              "stati segnalati incidenti."),
             ("Azioni richieste", "1. Interrompere immediatamente l'uso del lotto interessato. 2. Bloccare tutte le unità presenti "
              "e restituirle al proprio distributore o al fabbricante. 3. Distributori: trasmettere senza ritardo la presente "
              "informazione a tutti i clienti che hanno ricevuto il lotto e documentarne la trasmissione. 4. Restituire il modulo "
              "di riscontro entro il 20/11/2026."),
             ("Accredito", "Le unità restituite saranno integralmente accreditate o sostituite."),
             ("Autorità", "L'autorità competente tedesca (BfArM) è stata informata della presente azione.")]
    for h, t in paras:
        if t:
            st += [Pp(h, "h3", St), Pp(t, "j", St)]
        else:
            st.append(Pp(h, "n", St))
    st += [Spacer(1, 6 * mm), Pp(f"Friburgo in Brisgovia, {d_it(f['data'])}", "n", St),
           Pp("Michael Brugger\nResponsabile del sistema di gestione qualità", "n", St)]
    return st


def recall_letter_bytes(lang="de"):
    return pdf(recall_story(lang), title="Dringende Sicherheitsinformation" if lang == "de" else "Informazione urgente di sicurezza",
               author="Kessler Wundversorgung GmbH", creator="Microsoft Word", on_page=_mfr_header("M05"), margins=(20, 20, 34, 20))


def fsca_customer_story(fsca_id, cust):
    f = FSCA[fsca_id]
    c = CLI[cust]
    row = next(x for x in FSCA_CLI if x["avviso"] == fsca_id and x["cliente"] == cust)
    St = S(9.4, "Times")
    item = f["articoli"].split("|")[0]
    a = ART[item]
    mfr = SUP[f["fabbricante"]]
    day = row["data_comunicazione"]
    r = R("fscalet", fsca_id, cust)
    prot = f"QR/{dd(day).year}/{r.randint(300, 399) if fsca_id.startswith('FSCA') else r.randint(400, 499)}"
    dest = [c["ragione_sociale"], c["indirizzo"], f"{c['cap']} {c['comune']} ({c['provincia']})"]
    att = "Alla c.a. della Direzione Sanitaria e del Responsabile Vigilanza Dispositivi Medici" if c["tipo"] == "pubblico" else \
        f"Alla c.a. di {c['contatto']} - {c['ruolo_contatto']}"
    st = [Pp(f"Bologna, {d_it(day)}", "r", St), Pp(f"Prot. {prot}", "n", St), Spacer(1, 3 * mm),
          Pp("Spett.le\n" + "\n".join(dest) + f"\nPEC: {c['pec']}" if c["pec"] else "Spett.le\n" + "\n".join(dest), "n", St),
          Pp(att, "n", St), Spacer(1, 4 * mm),
          Pp(("Oggetto: Trasmissione avviso di sicurezza " if fsca_id.startswith("FSCA") else "Oggetto: Richiamo volontario di lotto ")
             + f"{f['id']} - {mfr['ragione_sociale']} - {a['descrizione']} (REF {a['ref']})", "b", St), Spacer(1, 3 * mm)]
    intro = (f"Gentili Signori,\nin qualità di distributore e ai sensi dell'art. 14, paragrafo 2, del Regolamento (UE) 2017/745, "
             f"Vi trasmettiamo in allegato l'avviso di sicurezza emesso dal fabbricante {mfr['ragione_sociale']} in data "
             f"{d_it(f['data'])}, relativo al dispositivo in oggetto.") if fsca_id.startswith("FSCA") else (
             f"Gentili Signori,\nVi informiamo che il fabbricante {mfr['ragione_sociale']} ha avviato in data {d_it(f['data'])} "
             f"il richiamo volontario del lotto indicato di seguito. In allegato la comunicazione del fabbricante con la "
             f"traduzione in lingua italiana.")
    st.append(Pp(intro, "j", St))
    st.append(Pp("Dai nostri registri di tracciabilità risultano consegnati alla Vostra struttura i seguenti lotti interessati:", "j", St))
    rows_ = [["DDT n.", "Data", "Codice", "Lotto", "Scadenza", "Quantità"]]
    for did in row["ddt"].split("|"):
        dd_ = DDT[did]
        for l in DLINES[did]:
            if l["lotto"] in row["lotti"].split("|") and l["articolo"] == item:
                rows_.append([dd_["numero"], d_it(dd_["data"]), l["articolo"], l["lotto"], d_it(l["scadenza"]), D.num(int(l["qta"]), 0)])
    st.append(D.table(rows_, [20 * mm, 24 * mm, 32 * mm, 30 * mm, 26 * mm, 24 * mm], right=(5,), font_size=8.4, S=St))
    st.append(Spacer(1, 3 * mm))
    st.append(Pp("Vi chiediamo di:", "n", St))
    acts = ["verificare le giacenze presso la farmacia e i reparti e mettere in quarantena le unità non utilizzate dei lotti sopra indicati;",
            "restituirci il modulo di riscontro allegato, compilato e firmato, anche in caso di giacenza nulla, a qualita@medivalle-forniture.it "
            f"o via PEC a {PEC_ADDR};",
            "concordare con il nostro servizio clienti il ritiro delle unità in quarantena, che saranno sostituite o accreditate."]
    for i, t in enumerate(acts, 1):
        st.append(Pp(f"{i}) {t}", "n", St))
    st += [Spacer(1, 3 * mm), Pp("Restiamo a disposizione per ogni chiarimento. Distinti saluti.", "n", St), Spacer(1, 5 * mm),
           Pp(RAGIONE, "n", St), D.Signature(("elena", fsca_id, cust), w=40 * mm),
           Pp(f"{ELENA['name']}\n{ELENA['title']}\nTel. {TEL} - {ELENA['email']}", "n", St), Spacer(1, 3 * mm),
           Pp("Allegati: avviso del fabbricante; modulo di riscontro.", "s", St)]
    return st


def fsca_customer_letter_bytes(fsca_id, customer_code):
    return pdf(fsca_customer_story(fsca_id, customer_code), title=f"Comunicazione {fsca_id}", author=ELENA["name"],
               creator="Microsoft Word", on_page=medivalle_letterhead(), margins=(22, 22, 34, 20))


def write_fsca_register(base):
    path = os.path.join(base, "Registro FSCA e richiami 2026.xlsx")
    av = [["Riferimento", "Fabbricante", "Tipo", "Data avviso", "Ricevuto via", "Codici", "Lotti", "Motivo", "Comunicazione clienti entro",
           "Stato"]]
    for f in FSCA.values():
        if f["id"] == "FSCA-NR-2026-01":
            continue  # informative notice, written below as Elena typed it
        av.append([f["id"], SUP[f["fabbricante"]]["nickname"], f["tipo"], dd(f["data"]), "PEC + e-mail qualita@",
                   f["articoli"].replace("|", ", "), f["lotti"].replace("|", ", "), f["motivo"], dd(f["data_comunicazione_clienti"]),
                   "Chiuso lato clienti" if f["id"].startswith("FSCA") else "Resi in corso"])
    av.append(["FSCA-NR-2026-01", "Nordhavn", "FSN informativo (nessun lotto distribuito in Italia)", dt.date(2026, 3, 18), "e-mail",
               "MV-FIL-HME", "-", "Aggiornamento istruzioni per l'uso: durata massima di utilizzo 24 h", None, "Chiuso"])
    cl = [["Riferimento", "Cliente", "Codice TS", "Lotti consegnati", "Q.tà consegnata", "DDT", "Data comunicazione", "Canale",
           "Prot.", "Riscontro ricevuto il", "Q.tà in quarantena dichiarata"]]
    for row in FSCA_CLI:
        if row["comunicato"] != "true":
            continue
        r = R("fscalet", row["avviso"], row["cliente"])
        prot = f"QR/2026/{r.randint(300, 399) if row['avviso'].startswith('FSCA') else r.randint(400, 499)}"
        back = dd(row["data_comunicazione"]) + dt.timedelta(days=R("risc", row["avviso"], row["cliente"]).randint(2, 12))
        got = back <= dt.date(2026, 11, 30) and R("risc2", row["avviso"], row["cliente"]).random() < 0.85
        cl.append([row["avviso"], CLI[row["cliente"]]["ragione_sociale"], CLI[row["cliente"]]["ts_code"], row["lotti"].replace("|", ", "),
                   int(row["qta_consegnata"]), row["ddt"].replace("DDT-", "").replace("|", ", "), dd(row["data_comunicazione"]),
                   row["canale"], prot, back if got else None,
                   int(int(row["qta_consegnata"]) * R("q", row["cliente"]).uniform(0.1, 0.45)) if got else None])
    D.xlsx(path, [{"name": "Avvisi", "rows": av, "autofilter": True}, {"name": "Clienti informati", "rows": cl, "autofilter": True,
                                                                       "formats": {4: "#,##0", 10: "#,##0"}}],
           creator="Elena Marino", when=dt.datetime(2026, 11, 26, 16, 5))
    REG.add("qualita", path, tipo="registro_fsca", riferimento="FSCA-VT-2026-07|RICH-KW-2026-03", data="2026-11-26", lingua="it",
            scansionato=False, trampa="C09 Villa Fiorita missing for FSCA-VT-2026-07 (received the lots)")
    return 1


# ------------------------------------------------------------------ run
def _scan_bytes(data, seed, when):
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        src, dst = os.path.join(td, "a.pdf"), os.path.join(td, "b.pdf")
        with open(src, "wb") as f:
            f.write(data)
        D.scan(src, dst, seed, when=when)
        with open(dst, "rb") as f:
            return f.read()


def run():
    base = out(SRV, *QR_DIR)
    n = 0
    cert_dir = os.path.join(base, "Certificazioni CE-MDR")
    for cid in (["CRT-01", "CRT-05", "CRT-06", "CRT-08"] if sample() else sorted(CERT)):
        c = CERT[cid]
        folder = os.path.join(cert_dir, SUP[c["fabbricante"]]["nickname"])
        data = cert_pdf_bytes(cid)
        scanned = cid in CERT_SCANNED
        if scanned:
            data = _scan_bytes(data, ("cert", cid), dd(c["emesso"]))
        p = save(os.path.join(folder, CERT_FILENAME[cid]), data)
        REG.add("qualita", p, tipo="certificato_on", riferimento=cid, data=c["emesso"], lingua=_cert_texts(c)["lang"],
                scansionato=scanned, trampa="")
        n += 1
    # Arnoldi extension letter (scanned paper letter)
    p = os.path.join(cert_dir, "Arnoldi", "Lettera CertiMed proroga 2023-607 cert 1093.pdf")
    save(p, _scan_bytes(proroga_letter_bytes(), "proroga", dt.date(2024, 3, 18)))
    REG.add("qualita", p, tipo="lettera_proroga_2023_607", riferimento="CRT-05", data="2024-03-14", lingua="it", scansionato=True, trampa="")
    n += 1
    for did in (["DOC-01", "DOC-08", "DOC-13"] if sample() else sorted(d for d in DOC if DOC[d]["presente_in_server"] == "true")):
        d = DOC[did]
        folder = os.path.join(cert_dir, SUP[d["fabbricante"]]["nickname"])
        data = doc_pdf_bytes(did)
        scanned = did in DOC_SCANNED
        if scanned:
            data = _scan_bytes(data, ("doc", did), dd(d["data"]))
        p = save(os.path.join(folder, DOC_FILENAME[did]), data)
        REG.add("qualita", p, tipo="dichiarazione_conformita", riferimento=did, data=d["data"], lingua=MFR_LANG[d["fabbricante"]],
                scansionato=scanned, trampa="")
        n += 1
    n += write_register(base)
    # FSCA / recall folder
    av = os.path.join(base, "Avvisi di sicurezza e richiami")
    f1 = os.path.join(av, "2026-10 FSCA-VT-2026-07 Valtrebbia CVC 3 lumi")
    p = save(os.path.join(f1, "FSN Valtrebbia FSCA-VT-2026-07 rev1.pdf"), fsca_notice_bytes("FSCA-VT-2026-07", 1))
    REG.add("qualita", p, tipo="fsca_avviso", riferimento="FSCA-VT-2026-07", data="2026-10-13", lingua="it", scansionato=False, trampa="")
    p = save(os.path.join(f1, "Modulo di riscontro FSCA-VT-2026-07.pdf"), fsca_reply_form_bytes("FSCA-VT-2026-07", 1))
    REG.add("qualita", p, tipo="fsca_modulo_riscontro", riferimento="FSCA-VT-2026-07", data="2026-10-13", lingua="it", scansionato=False, trampa="")
    n += 2
    f2 = os.path.join(av, "2026-11 Richiamo Kessler lotto " + FSCA["RICH-KW-2026-03"]["lotti"])
    p = save(os.path.join(f2, "Kessler Rueckruf RICH-KW-2026-03.pdf"), recall_letter_bytes("de"))
    REG.add("qualita", p, tipo="richiamo_lettera", riferimento="RICH-KW-2026-03", data="2026-11-09", lingua="de", scansionato=False, trampa="")
    p = save(os.path.join(f2, "Kessler richiamo - traduzione IT.pdf"), recall_letter_bytes("it"))
    REG.add("qualita", p, tipo="richiamo_lettera", riferimento="RICH-KW-2026-03", data="2026-11-09", lingua="it", scansionato=False, trampa="")
    n += 2
    letters = [r for r in FSCA_CLI if r["comunicato"] == "true"]
    seen = set()
    for row in letters:
        key = row["avviso"]
        if sample() and key in seen:
            continue
        seen.add(key)
        folder = f1 if key.startswith("FSCA") else f2
        nick = CLI[row["cliente"]]["nickname"]
        day = dd(row["data_comunicazione"])
        name = (f"Lettera FSCA {nick} {day.strftime('%d-%m-%Y')}.pdf" if key.startswith("FSCA")
                else f"Comunicazione richiamo Kessler - {nick}.pdf")
        p = save(os.path.join(folder, "Comunicazioni ai clienti", D.fname(name)), fsca_customer_letter_bytes(key, row["cliente"]))
        REG.add("qualita", p, tipo="comunicazione_cliente", riferimento=f"{key}|{row['cliente']}", data=row["data_comunicazione"],
                lingua="it", scansionato=False, trampa="")
        n += 1
    n += write_fsca_register(av)
    return n
