"""Supplier invoices of the Swedish companies as Fortnox keeps them (the invoice image attached to each supplier invoice):
each supplier with its own layout, language and numbering. Amounts are those of facturas_compra.csv."""
import datetime as dt
from decimal import Decimal

from reportlab.lib import colors

from .base import D, V, CO, Out, F_SE, n_sv, n_de, n_en, d_sv, d_de, q, Z, START, END, reg, R

S = D.styles(8.4, "Helvetica")
GOODS_TXT = {
    "Brenner Wälzlager GmbH": ["Rillenkugellager 62xx-2RS", "Pendelrollenlager 222xx EK", "Kegelrollenlager 322xx", "Zylinderrollenlager NU 22xx", "Stehlagereinheiten UCP"],
    "Tecnotrasmissioni Lombarda S.p.A.": ["Riduttori a vite senza fine", "Giunti elastici", "Pulegge Taper Lock", "Catene a rulli 12B", "Motoriduttori coassiali"],
    "Hydroflex Oy": ["Hydraulic hoses 2SN", "Gear pumps", "Directional valves NG6/NG10", "Pressure filters", "Fittings BSP"],
    "Pneumatik Werke Stade GmbH": ["Normzylinder ISO 15552", "Magnetventile 5/2", "Wartungseinheiten", "Steckverschraubungen", "PU-Schläuche"],
    "Dichtungstechnik Rhein-Main GmbH": ["O-Ring-Sortimente NBR", "Radialwellendichtringe", "V-Ringe", "Hydraulikdichtsätze"],
    "Kettenwerk Bayreuth GmbH": ["Rollenketten DIN 8187", "Kettenräder", "Kettenschlösser"],
    "Rodamientos Navarra S.A.": ["Rodamientos rígidos de bolas", "Soportes de pie", "Rodamientos de agujas"],
    "Transmisiones Gipuzkoa S.L.": ["Acoplamientos elásticos", "Casquillos cónicos", "Poleas trapeciales"],
}
SV_GOODS = ["Tätningar och O-ringar", "Kugghjul och kedjehjul", "Hydraulikkomponenter", "Kilremmar och remskivor", "Smörjmedel", "Handverktyg"]
SV_SERV = {"freight": "Transporter enligt specifikation", "rent": "Hyra lokal Exportgatan 46", "energy": "Elförbrukning och nätavgift",
           "lease": "Leasing truckar enligt avtal", "temp": "Inhyrd personal enligt tidrapport", "it": "IT-drift, licenser och support",
           "office": "Lokalservice enligt avtal", "packaging": "Wellpapp och emballage", "telecom": "Telefoni och datakommunikation",
           "insurance": "Företagsförsäkring, kvartalspremie", "audit": "Revision och rådgivning enligt specifikation",
           "legal": "Juridisk rådgivning enligt specifikation", "travel": "Resor och logi enligt bilaga", "consulting": "Konsulttjänster enligt avtal"}


def _lines(p, sp):
    r = R("suplines", p["number"], sp["name"])
    if p["kind"] == "goods":
        names = GOODS_TXT.get(sp["name"], SV_GOODS)
        k = r.randint(2, min(5, len(names)))
        names = r.sample(names, k)
    else:
        names = [SV_SERV.get(p["kind"], "Tjänster")]
    ws = [r.uniform(0.5, 1.5) for _ in names]
    out, acc = [], Z
    for i, (nm, w) in enumerate(zip(names, ws)):
        amt = q(p["net"] * Decimal(str(w / sum(ws)))) if i < len(names) - 1 else p["net"] - acc
        acc += amt
        out.append((nm, amt))
    return out


def invoice(p, co, path):
    sp = V.SUPP[(co, p["supplier"])]
    cc = sp["country"]
    lang = {"SE": "sv", "DE": "de", "IT": "en", "FI": "en", "ES": "en"}[cc]
    nf = {"sv": n_sv, "de": n_de, "en": n_en}[lang]
    df = {"sv": d_sv, "de": d_de, "en": lambda d: d.strftime("%d/%m/%Y")}[lang]
    T = {"sv": ("FAKTURA", "Fakturanummer", "Fakturadatum", "Förfallodatum", "Kundnummer", "Benämning", "Belopp", "Netto", "Moms 25 %", "Att betala",
                "Omvänd betalningsskyldighet"),
         "de": ("RECHNUNG", "Rechnungsnummer", "Rechnungsdatum", "Fällig am", "Kundennummer", "Bezeichnung", "Betrag", "Nettobetrag", "USt",
                "Rechnungsbetrag", "Steuerfreie innergemeinschaftliche Lieferung (§ 4 Nr. 1b UStG) – Steuerschuldnerschaft des Leistungsempfängers"),
         "en": ("INVOICE", "Invoice no.", "Invoice date", "Due date", "Customer no.", "Description", "Amount", "Net", "VAT", "Total",
                "Intra-Community supply exempt (Art. 138 Directive 2006/112/EC) – reverse charge")}[lang]
    style = R("supstyle", sp["name"]).randint(0, 2)
    buyer = CO[co]
    head_color = ["#2E4A2E", "#5A1E1E", "#1E3A5A"][style]
    st = []
    title = D.P(sp["name"], "h1", S)
    st += [title, D.P({"SE": "Sverige", "DE": "Deutschland", "IT": "Italia", "FI": "Suomi / Finland", "ES": "España"}[cc] + f" · VAT {sp['vat']}", "s", S),
           D.Spacer(1, 8)]
    cust_no = str(R("custno", sp["name"], co).randint(10000, 99999))
    info = [(T[1], p["number"]), (T[2], df(p["date"])), (T[3], df(p["due"])), (T[4], cust_no)]
    adr = "\n".join([buyer["name"], "Leverantörsfakturor" if co else "", buyer["street"], f"{buyer['zip']} {buyer['city']}", "Sweden" if lang != "sv" else ""])
    blk = D.Table([[D.P(adr, "n", S), D.kv_table(info, [36 * D.mm, 36 * D.mm], font_size=8, S=S)]], colWidths=[95 * D.mm, 80 * D.mm])
    st += [blk, D.Spacer(1, 6), D.P(T[0], "h2", S)]
    rows = [[T[5], f"{T[6]} {p['ccy']}"]] + [[nm, nf(a)] for nm, a in _lines(p, sp)]
    st.append(D.table(rows, [130 * D.mm, 40 * D.mm], right=(1,), font_size=8, S=S, header_bg="#E6E6E6"))
    tot = [[T[7], nf(p["net"])], [T[8], nf(p["vat"])], [T[9], f"{nf(p['total'])} {p['ccy']}"]]
    st += [D.Spacer(1, 4), D.Table([["", D.table(tot, [40 * D.mm, 35 * D.mm], header=False, right=(1,), font_size=8.6, S=S, grid=False, bold_rows=(-1,))]],
                                   colWidths=[95 * D.mm, 80 * D.mm])]
    if p["vat_mode"] == "eu_rc":
        st += [D.Spacer(1, 4), D.P(T[10] + f". Buyer VAT {buyer['vat']}.", "s", S)]
    r = R("supbankpdf", sp["name"])
    pay = (f"Bankgiro {r.randint(100, 999)}-{r.randint(1000, 9999)} · OCR {r.randint(10 ** 9, 10 ** 10 - 1)}" if cc == "SE" else
           f"IBAN {V.iban({'DE': 'DE', 'IT': 'IT', 'FI': 'FI', 'ES': 'ES'}[cc], {'DE': f'{r.randint(10000000, 99999999)}{r.randint(10 ** 9, 10 ** 10 - 1)}', 'IT': f'X0306909606100000{r.randint(100000, 999999)}', 'FI': f'{r.randint(10 ** 13, 10 ** 14 - 1)}', 'ES': f'2100{r.randint(1000, 9999)}{r.randint(10, 99)}{r.randint(10 ** 9, 10 ** 10 - 1)}'}[cc])}")
    st += [D.Spacer(1, 6), D.P(pay, "s", S)]
    if cc == "SE":
        st.append(D.P("Godkänd för F-skatt. Dröjsmålsränta enligt räntelagen.", "xs", S))

    def band(canv, doc):
        canv.saveState()
        canv.setFillColor(colors.HexColor(head_color))
        canv.rect(0, 287 * D.mm, 210 * D.mm, 10 * D.mm, stroke=0, fill=1)
        canv.restoreState()
    D.build_pdf(path, st, title=f"{T[0]} {p['number']}", author=sp["name"], creator="Invoice", on_page=band)
    return path


def run(sample=False):
    n = 0
    for co in ("SE", "NG"):
        ps = [p for p in V.PURCH if p["company"] == co and START <= p["date"] <= END]
        if sample:
            ps = ps[:2]
        folder = "Lindqvist Sverige AB" if co == "SE" else "Lindqvist Nordic Group AB"
        for p in ps:
            sp = V.SUPP[(co, p["supplier"])]
            nm = D.fname(f"{V.slug(sp['name'])[:18]}_{p['number']}") + ".pdf"
            path = Out.p(F_SE, "ERP - Fortnox", folder, "Leverantörsfakturor - bilagor", f"{p['date'].year}-{p['date'].month:02d}", nm)
            invoice(p, co, path)
            reg(path, "supplier_invoice_pdf", co, ref=p["number"], date=p["date"])
            n += 1
    return n
