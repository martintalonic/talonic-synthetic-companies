"""Technical data sheets on the server (Archivos - Server/Prodotti/Schede tecniche/<manufacturer>/).

One sheet per product group and manufacturer, two pages, in the manufacturer's language: description and intended use,
materials, sterilisation, shelf life, storage, warnings, then the REF table with class, CND, UDI-DI, register number and
packaging. scheda_bytes(key) gives the PDF of a group (key as in qualita.GROUP)."""
import os
from collections import defaultdict

from reportlab.platypus import Spacer, PageBreak

from .base import D, R, out, SRV, REG, sample, ART, SUP, CERT
from .qualita import GROUP, grp, item_name, MFR_LANG, basic_udi, _mfr_header, SRN

mm = D.mm

# per group: (title, description, materials, features, warnings) in the manufacturer's language
TXT = {
    "CVC": ("Scheda tecnica - Cateteri venosi centrali e PICC in poliuretano",
            "Cateteri venosi centrali a breve termine (fino a 30 giorni) in poliuretano termosensibile radiopaco, a 1, 2 e 3 lumi, "
            "forniti in kit per inserzione con tecnica di Seldinger; catetere PICC 4 Fr a punta aperta con kit di microintroduzione.",
            "Catetere: poliuretano termoplastico radiopaco (solfato di bario). Prolunghe: PVC privo di DEHP. Connettori luer lock: "
            "policarbonato. Filo guida: nitinol con punta a J 0,032\". Ago introduttore: acciaio inox AISI 304.",
            ["Punta morbida atraumatica, marcature di profondità ogni centimetro", "Clamp scorrevoli colorati per l'identificazione dei lumi",
             "Kit completo: catetere, filo guida con avanzatore, dilatatore, ago introduttore 18G, siringa 5 ml, bisturi, alette di fissaggio",
             "Privo di lattice di gomma naturale e di DEHP"],
            ["Non utilizzare se la confezione è aperta o danneggiata", "Dispositivo monouso: non risterilizzare",
             "Utilizzare esclusivamente da personale medico addestrato", "Verificare la posizione della punta con RX o ECG intracavitario"]),
    "AGC": ("Scheda tecnica - Aghi cannula periferici di sicurezza",
            "Catetere venoso periferico con dispositivo di protezione passiva dalle punture accidentali, valvola emostatica anti-reflusso "
            "e alette di fissaggio; conforme alla Direttiva 2010/32/UE per la prevenzione delle ferite da taglio e da punta.",
            "Cannula: poliuretano radiopaco. Ago: acciaio inox con triplice affilatura. Protezione: policarbonato. Valvola: silicone.",
            ["Attivazione passiva della protezione al ritiro dell'ago", "Camera di reflusso trasparente", "Codice colore secondo ISO 10555-5",
             "Porta di iniezione con tappo a cerniera"],
            ["Non reinserire l'ago nella cannula", "Dispositivo monouso", "Eliminare negli appositi contenitori per taglienti"]),
    "INF": ("Scheda tecnica - Set per infusione",
            "Set per la somministrazione endovenosa di soluzioni per gravità (con regolatore di flusso a rotella) e per pompa volumetrica "
            "(segmento pompa in silicone e filtro da 15 micron).",
            "Tubo: PVC privo di DEHP / poliolefine. Perforatore: ABS. Camera di gocciolamento: PVC flessibile con filtro 15 µm. "
            "Connettore paziente: luer lock rotante.",
            ["Presa d'aria con filtro antibatterico", "Punto di iniezione senza ago", "20 gocce = 1 ml ± 0,1 ml"],
            ["Sostituire secondo i protocolli della struttura (max 96 h)", "Non utilizzare con soluzioni lipidiche se non indicato"]),
    "VIT": ("Scheda tecnica - Viti per osteosintesi in titanio",
            "Viti corticali autofilettanti Ø 3,5 e 4,5 mm e viti spongiose cannulate Ø 6,5 mm, fornite sterili in confezione singola, "
            "per la fissazione di fratture, osteotomie e artrodesi, in combinazione con le placche Orthelia.",
            "Lega di titanio Ti-6Al-4V ELI secondo ISO 5832-3, anodizzazione di tipo II.",
            ["Testa esagonale 2,5 / 3,5 mm", "Punta autofilettante con tre scanalature", "Codice colore per diametro",
             "Compatibilità RM: condizionata (vedere istruzioni per l'uso)"],
            ["Non riutilizzare né risterilizzare", "Utilizzare esclusivamente lo strumentario dedicato", "Controindicato in caso di infezione attiva"]),
    "PLC": ("Scheda tecnica - Placche a stabilità angolare",
            "Placche a basso profilo con fori combinati (compressione / stabilità angolare) per la fissazione di fratture delle ossa lunghe "
            "e placca volare anatomica per il radio distale, destra e sinistra.",
            "Lega di titanio Ti-6Al-4V ELI secondo ISO 5832-3.",
            ["Spessore 3,3 mm, profilo arrotondato", "Fori filettati per viti a stabilità angolare Ø 3,5 mm", "Fornite sterili, confezione singola"],
            ["Non modellare ripetutamente la placca", "Rimozione secondo valutazione clinica"]),
    "SIR": ("Scheda tecnica - Siringhe monouso sterili luer lock",
            "Siringhe ipodermiche a tre pezzi con attacco luer lock centrale (2,5-20 ml) e siringa da 50 ml per pompa a siringa con "
            "flangia compatibile con le principali pompe in commercio.",
            "Cilindro e stantuffo: polipropilene. Guarnizione: gomma sintetica priva di lattice. Lubrificante: olio di silicone medicale.",
            ["Scala graduata indelebile ad alta leggibilità", "Anello di arresto dello stantuffo", "Privo di lattice e di DEHP"],
            ["Dispositivo monouso", "Non utilizzare se la confezione è danneggiata"]),
    "AGO": ("Scheda tecnica - Aghi ipodermici monouso",
            "Aghi ipodermici sterili con raccordo luer codificato a colori secondo ISO 6009, cappuccio protettivo e affilatura trifacettata.",
            "Cannula: acciaio inox AISI 304, siliconata. Raccordo: polipropilene.",
            ["Parete sottile per flusso elevato", "Codice colore 21G verde, 23G blu"], ["Non reincappucciare", "Eliminare nei contenitori per taglienti"]),
    "ACC": ("Scheda tecnica - Rubinetti a tre vie e prolunghe",
            "Rubinetto a tre vie con rotazione a 360° e prolunga per infusione da 150 cm con raccordi luer lock maschio/femmina.",
            "Corpo rubinetto: policarbonato; leva: polietilene. Prolunga: PVC privo di DEHP.",
            ["Resistenza a pressioni fino a 4 bar", "Indicatore di direzione del flusso"], ["Verificare la tenuta dei raccordi prima dell'uso"]),
    "TEL": ("Technisches Datenblatt - Sterile OP-Abdecktücher und Abdeck-Sets",
            "Sterile Einmal-Abdecktücher und prozedurenspezifische Abdeck-Sets (Laparotomie, Kniearthroskopie) sowie Mayo-Tischbezüge "
            "aus mehrlagigem Vlies mit flüssigkeitsdichter Folienverstärkung im kritischen Bereich.",
            "Zweilagiges Laminat aus Polypropylen-Spinnvlies und Polyethylen-Folie, 56 g/m²; Verstärkungszone 110 g/m²; Klebestreifen "
            "Acrylat-Klebstoff.",
            ["Erfüllt EN 13795-1 (Hochleistungsbereich)", "Flüssigkeitsabweisend, fusselarm", "Klebeband mit Schutzpapier",
             "Instrumententaschen und Schlauchhalter im Set"],
            ["Nicht resterilisieren", "Nur einmal verwenden", "Bei beschädigter Sterilverpackung nicht verwenden"]),
    "CAM": ("Technisches Datenblatt - Sterile verstärkte OP-Mäntel",
            "Sterile Einmal-OP-Mäntel mit Verstärkung an Brust und Ärmeln, Strickbündchen und Gürtel mit Übergabekarte.",
            "SMS-Vlies 35 g/m², Verstärkung PE-Folie laminiert; Bündchen Polyester.",
            ["EN 13795-1 Hochleistungsbereich", "Steril verpackt mit 2 Handtüchern", "Größen L und XL"],
            ["Nicht resterilisieren", "Nur einmal verwenden"]),
    "MEDAG": ("Technisches Datenblatt - Silberhaltige PU-Schaumverbände",
              "Antimikrobieller Polyurethan-Schaumverband mit ionischem Silber zur Versorgung von mittel bis stark exsudierenden, "
              "kritisch kolonisierten oder infektionsgefährdeten Wunden.",
              "Hydrophiler PU-Schaum mit Silbersulfat (1,2 mg Ag/cm²), semipermeable PU-Deckfolie.",
              ["Hohe Absorptionskapazität", "Silberfreisetzung bis zu 7 Tage", "Zuschneidbar"],
              ["Nicht bei bekannter Silberallergie anwenden", "Vor MRT-Untersuchungen entfernen"]),
    "MED": ("Technisches Datenblatt - Wundauflagen",
            "Sortiment steriler Wundauflagen: PU-Schaumverband mit Silikon-Haftrand, Hydrokolloidverband, Calciumalginat-Kompresse und "
            "postoperativer Vlies-Wundschnellverband.",
            "PU-Schaum, Hydrokolloidmasse (CMC/Pektin), Calciumalginat-Fasern, Viskose-Vlies mit Acrylat-Kleber.",
            ["Atmungsaktiv und wasserabweisend", "Schmerzarmer Verbandwechsel", "Einzeln steril verpackt"],
            ["Nicht resterilisieren", "Bei Anzeichen einer Infektion ärztlich abklären"]),
    "GUA": ("Technisches Datenblatt - Nitril-Untersuchungshandschuhe",
            "Puderfreie, unsterile Untersuchungshandschuhe aus Nitril, beidhändig tragbar, mit texturierten Fingerkuppen.",
            "Acrylnitril-Butadien-Kautschuk (NBR), chlorbehandelt; frei von Naturlatex.",
            ["AQL 1,5 (EN 455-1)", "Länge ≥ 240 mm, Wandstärke Finger 0,10 mm", "Chemikalienschutz EN ISO 374-1 Typ B",
             "100 Stück pro Spenderbox, 10 Boxen pro Karton"],
            ["Nur einmal verwenden", "Nicht für chirurgische Eingriffe"]),
    "STA": ("Product data sheet - Linear cutting, circular and skin staplers",
            "Single-use linear cutting stapler 60 mm with colour-coded reloads (medium and thick tissue), circular stapler 28 mm for "
            "end-to-end and end-to-side anastomoses, and 35-staple skin stapler.",
            "Staples: titanium (ASTM F67). Body: polycarbonate and stainless steel. Knife: stainless steel.",
            ["Up to 8 firings per instrument (linear cutter)", "Blue reload: 3.5 mm open staple height; green reload: 4.8 mm",
             "Circular stapler with tilt-top anvil and gap indicator"],
            ["Single use only", "Check tissue thickness before choosing the reload", "Do not use if the package is damaged"]),
    "CIR": ("Product data sheet - Anaesthesia breathing systems",
            "Adult coaxial (180 cm) and paediatric (150 cm) single-use breathing systems with reservoir bag, for use with anaesthesia "
            "workstations.",
            "Tubing: polyethylene, corrugated, expandable. Connectors: polypropylene 22F / 15M. Bag: TPE, latex-free.",
            ["Low resistance and compliance", "Gas sampling port with cap", "Supplied clean, single-patient use"],
            ["Replace according to the hospital protocol and at least every 7 days with a filter", "Do not clean or reuse"]),
    "ACCR": ("Product data sheet - HME filters, oxygen masks and reservoir bags",
             "Electrostatic HME bacterial/viral filter for adults, adult oxygen mask with 2 m tubing and 2 L reservoir bag.",
             "Filter media: electrostatic polypropylene; housing: polypropylene. Mask: PVC free of DEHP. Bag: TPE, latex-free.",
             ["BFE > 99.99 %, VFE > 99.9 %", "Moisture output 31 mg H2O/l at VT 500 ml", "Dead space 45 ml"],
             ["Replace every 24 h or when contaminated", "Not for use with nebulised drugs without bypass"]),
}
L = {"it": dict(spec="Caratteristiche", mat="Materiali", ster="Sterilizzazione", shelf="Validità", store="Conservazione",
                warn="Avvertenze", reg="Informazioni regolatorie", tab="Codici disponibili", use="Descrizione e destinazione d'uso",
                hdr=["REF", "Codice distributore", "Descrizione", "Classe", "CND", "UDI-DI", "N. RDM", "Conf."],
                months="mesi dalla data di produzione", st="Conservare tra +5 °C e +30 °C, in luogo asciutto e al riparo dalla luce",
                rev="Revisione", mfr="Fabbricante"),
     "de": dict(spec="Produktmerkmale", mat="Material", ster="Sterilisation", shelf="Haltbarkeit", store="Lagerung",
                warn="Warnhinweise", reg="Regulatorische Angaben", tab="Lieferbare Artikel", use="Beschreibung und Zweckbestimmung",
                hdr=["REF", "Händler-Nr.", "Bezeichnung", "Klasse", "CND (IT)", "UDI-DI", "RDM (IT)", "VE"],
                months="Monate ab Herstellungsdatum", st="Trocken und lichtgeschützt bei +5 °C bis +30 °C lagern",
                rev="Revision", mfr="Hersteller"),
     "en": dict(spec="Features", mat="Materials", ster="Sterilisation", shelf="Shelf life", store="Storage", warn="Warnings",
                reg="Regulatory information", tab="Available codes", use="Description and intended purpose",
                hdr=["REF", "Distributor code", "Description", "Class", "CND (IT)", "UDI-DI", "RDM (IT)", "Pack"],
                months="months from the date of manufacture", st="Store dry, away from direct sunlight, between +5 °C and +30 °C",
                rev="Revision", mfr="Manufacturer")}


def groups():
    g = defaultdict(list)
    for code in sorted(ART):
        g[grp(code)].append(code)
    return g


def scheda_story(key):
    items = groups()[key]
    mfr = GROUP[key][0]
    lang = MFR_LANG[mfr]
    T, Lg = TXT[key], L[lang]
    St = D.styles(8.8)
    a0 = ART[items[0]]
    r = R("scheda", key)
    rev = f"{r.randint(2, 7)}"
    st = [D.P(T[0], "h1", St), D.P(f"{Lg['rev']} {rev} - {SUP[mfr]['ragione_sociale']}", "s", St), Spacer(1, 3 * mm),
          D.P(Lg["use"], "h3", St), D.P(T[1], "j", St), D.P(Lg["mat"], "h3", St), D.P(T[2], "j", St),
          D.P(Lg["spec"], "h3", St)]
    for f in T[3]:
        st.append(D.P("• " + f, "n", St))
    shelf = {int(ART[i]["vita_utile_mesi"]) for i in items}
    steril = GROUP[key][3]
    st += [Spacer(1, 2 * mm), D.kv_table([(Lg["ster"], steril), (Lg["shelf"], f"{'/'.join(str(s) for s in sorted(shelf))} {Lg['months']}"),
                                         (Lg["store"], Lg["st"])], [40 * mm, 130 * mm], S=St),
           D.P(Lg["warn"], "h3", St)]
    for w in T[4]:
        st.append(D.P("• " + w, "n", St))
    st.append(PageBreak())
    st.append(D.P(Lg["tab"], "h2", St))
    rows = [Lg["hdr"]]
    for i in items:
        a = ART[i]
        unit = {"it": a["um"], "de": {"PZ": "Stk", "CF": "Box"}[a["um"]], "en": {"PZ": "pcs", "CF": "box"}[a["um"]]}[lang]
        rows.append([a["ref"], a["code"], item_name(i, lang), a["classe"] + ("s" if a["classe"] == "I" and a["sterile"] == "true" else ""),
                     a["cnd"], a["udi_di"], a["repertorio"], f"{a['confezione']} {unit}"])
    st.append(D.table(rows, [22 * mm, 22 * mm, 52 * mm, 11 * mm, 17 * mm, 24 * mm, 14 * mm, 12 * mm], font_size=6.9, S=St))
    st += [Spacer(1, 4 * mm), D.P(Lg["reg"], "h3", St)]
    cert = [c for c in CERT.values() if items[0] in c["articoli"].split("|")]
    cert = sorted(cert, key=lambda c: c["emesso"])[-1] if cert else None
    reg = [(Lg["mfr"], f"{SUP[mfr]['ragione_sociale']} - SRN {SRN[mfr]}"), ("Basic UDI-DI", basic_udi(items[0])),
           ({"it": "Normativa", "de": "Rechtsgrundlage", "en": "Legislation"}[lang],
            {"it": "Regolamento (UE) 2017/745", "de": "Verordnung (EU) 2017/745", "en": "Regulation (EU) 2017/745"}[lang]
            if not (cert and cert["regolamento"].startswith("MDD")) else "Direttiva 93/42/CEE"),
           ({"it": "Organismo notificato", "de": "Benannte Stelle", "en": "Notified body"}[lang],
            (f"{cert['numero'].split('-')[2]}" if cert else {"it": "-", "de": "nicht zutreffend (Klasse I)", "en": "-"}[lang]))]
    st.append(D.kv_table(reg, [40 * mm, 130 * mm], S=St))
    st += [Spacer(1, 4 * mm), D.P({"it": "I dati riportati sono indicativi e possono essere modificati senza preavviso. Fare sempre riferimento "
                                         "alle istruzioni per l'uso.",
                                   "de": "Technische Änderungen vorbehalten. Maßgeblich ist die Gebrauchsanweisung.",
                                   "en": "Specifications subject to change without notice. Always refer to the instructions for use."}[lang], "s", St)]
    return st


FILENAME = {"CVC": "ST_CVC_PICC_rev{r}.pdf", "AGC": "Scheda tecnica aghi cannula sicurezza.pdf", "INF": "scheda set infusione VT.pdf",
            "VIT": "Orthelia - scheda tecnica viti.pdf", "PLC": "Orthelia_scheda_placche_LCP.pdf", "SIR": "Siringhe luer lock - ST rev{r}.pdf",
            "AGO": "ST aghi ipodermici.pdf", "ACC": "Scheda tecnica rubinetti e prolunghe Arnoldi.pdf",
            "TEL": "Datenblatt Abdecktuecher.pdf", "CAM": "Datenblatt OP-Maentel verstaerkt.pdf", "MEDAG": "TDB Silberschaum.pdf",
            "MED": "Kessler Datenblatt Wundauflagen 2025.pdf", "GUA": "Datenblatt Nitril Untersuchungshandschuhe.pdf",
            "STA": "HSL staplers product data sheet.pdf", "CIR": "Nordhavn PDS breathing systems.pdf", "ACCR": "Nordhavn PDS HME masks bags.pdf"}


def scheda_bytes(key):
    mfr = GROUP[key][0]
    return D.pdf_bytes(scheda_story(key), title=TXT[key][0], author=SUP[mfr]["ragione_sociale"], creator="Adobe InDesign",
                       on_page=_mfr_header(mfr), margins=(20, 20, 34, 20), page_numbers="{p}/{n}")


def run():
    n = 0
    keys = list(groups())
    if sample():
        keys = ["CVC", "TEL", "STA"]
    for k in keys:
        mfr = GROUP[k][0]
        name = FILENAME[k].format(r=R("scheda", k).randint(2, 7))
        p = out(SRV, "Prodotti", "Schede tecniche", SUP[mfr]["nickname"], name)
        D.write_bytes(p, scheda_bytes(k))
        REG.add("schede", p, tipo="scheda_tecnica", riferimento="|".join(groups()[k]), gruppo=k, fabbricante=mfr,
                lingua=MFR_LANG[mfr], scansionato=False)
        n += 1
    return n
