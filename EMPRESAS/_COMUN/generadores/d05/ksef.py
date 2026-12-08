"""KSeF: FA(3) XML for every sales and purchase invoice, the UPO of each sending session, and the PDF visualisation
of sales invoices (sent to clients by e-mail).

Structure follows the FA(3) logical structure (Naglowek, Podmiot1, Podmiot2, Fa with P_ fields, Adnotacje, FaWiersz,
Platnosc, WarunkiTransakcji, Stopka). Not validated against the official XSD."""
import base64
import datetime as dt
import hashlib
from decimal import Decimal, ROUND_HALF_UP
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Spacer, Table, TableStyle

from . import base as B
from .base import D, dd, dec, pl, d_pl, P, table, kv, ZERO, Q2

NS = "http://crd.gov.pl/wzor/2025/06/25/13775/"
UPO_NS = "http://upo.schematy.mf.gov.pl/KSeF/v4-3"
QR_URL = "https://ksef-weryfikacja.example.invalid/client-app/invoice"  # fictional verification address
TZ = ZoneInfo("Europe/Warsaw")
FOLDER = "Facturacion - KSeF"
VAT_TXT = {"23": "23%", "0 KR": "0%", "np II": "np.", "np I": "np.", "0": "0%", "np": "np.", "zw": "zw."}


def x(s):
    return escape(str(s))


def money(v):
    return f"{Decimal(v).quantize(Q2):.2f}"


def utc(t):
    return t.replace(tzinfo=TZ).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def vat_kind_for(inv, l):
    return l["vat"]


# ------------------------------------------------------------------ line texts (shared by XML and PDF)
def line_text(inv, l, lang="pl"):
    o = B.ORD_BY.get(l["order"]) if l["order"] else None
    if l["kind"] == "fracht":
        ln = B.LANES[o["lane"]]
        so, sd = B.SITES[o["origin"]], B.SITES[o["dest"]]
        k = B.KUR_BY[o["kurs"]]
        plate = B.VEH[k["tms_vehicle"]]["plate"] if k["own"] == "true" else k["sub_plate"]
        t = (f"Usługa transportowa {so['city']} ({so['country']}) – {sd['city']} ({sd['country']})"
             + (f" + {B.SITES[o['second_drop']]['city']}" if o["second_drop"] else "")
             + f", zlec. {o['id']}, zlec. klienta {o['client_ref']}"
             + (f", CMR {o['cmr_no']}" if o["cmr_no"] else "") + f", nr rej. {plate}, załadunek {d_pl(dd(o['load_slot'][:10]))}")
        return t
    if l["kind"] == "postój":
        place = B.SITES[o["origin"]]["city"] if l["stop"] == "załadunek" else (
            B.SITES[o["second_drop"]]["city"] if l["stop"] == "rozładunek 2" else B.SITES[o["dest"]]["city"])
        return f"Postój ponad czas wolny ({l['stop']} {place}) – {l['qty']} h, zlec. {o['id']}"
    if l["kind"] == "dodatkowy punkt":
        return f"Dodatkowy punkt rozładunku ({B.SITES[o['second_drop']]['city']}), zlec. {o['id']}"
    if l["kind"] == "dopłata paliwowa":
        fm = int(l["fuel_month"])
        pct = Decimal(l["fuel_pct"])
        # the index month actually used: the previous month, except Electra-Dom October (August's index)
        used = fm - 1
        if inv["client"] == "K06" and fm == 10:
            used = 8
        idx = B.FUEL_IDX[f"2026-{used:02d}"]
        return (f"Dopłata paliwowa {pl(pct, 1)}% do frachtów z załadunkiem w {fm:02d}/2026 "
                f"(indeks ON {used:02d}/2026: {pl(idx)} zł/l) od kwoty {pl(dec(l['fuel_base']))} {inv['currency']}")
    if l["kind"] == "korekta":
        return l["text"]
    return l["text"]


def unit_for(l):
    return {"fracht": "usł.", "postój": "h", "dodatkowy punkt": "szt.", "dopłata paliwowa": "usł.",
            "składowanie": "pal./mc", "przyjęcie": "pal.", "wydanie": "pal.", "korekta": "usł."}.get(l["kind"], "usł.")


# ------------------------------------------------------------------ party blocks
def party_wt():
    return (f"<DaneIdentyfikacyjne><NIP>{B.NIP}</NIP><Nazwa>{x(B.NAME)}</Nazwa></DaneIdentyfikacyjne>"
            f"<Adres><KodKraju>PL</KodKraju><AdresL1>{x(B.ADDR1)}</AdresL1><AdresL2>{x(B.ADDR2)}</AdresL2></Adres>"
            f"<DaneKontaktowe><Email>{B.MAILBOX['rozliczenia']}</Email><Telefon>{x(B.TEL)}</Telefon></DaneKontaktowe>")


def party_client(code, name):
    c = B.CUS[code]
    if c["country"] == "PL":
        ident = f"<NIP>{c['nip']}</NIP><Nazwa>{x(name)}</Nazwa>"
    else:
        ident = f"<KodUE>{c['vat_id'][:2]}</KodUE><NrVatUE>{c['vat_id'][2:]}</NrVatUE><Nazwa>{x(name)}</Nazwa>"
    return (f"<DaneIdentyfikacyjne>{ident}</DaneIdentyfikacyjne><Adres><KodKraju>{c['country']}</KodKraju>"
            f"<AdresL1>{x(c['street'])}</AdresL1><AdresL2>{x(c['postal'] + ' ' + c['city'])}</AdresL2></Adres>"
            f"<JST>2</JST><GV>2</GV>")


def party_sup(s):
    return (f"<DaneIdentyfikacyjne><NIP>{s['nip']}</NIP><Nazwa>{x(s['name'])}</Nazwa></DaneIdentyfikacyjne>"
            f"<Adres><KodKraju>PL</KodKraju><AdresL1>{x(s['street'])}</AdresL1><AdresL2>{x(s['postal'] + ' ' + s['city'])}"
            f"</AdresL2></Adres><DaneKontaktowe><Email>{x(s['email'])}</Email></DaneKontaktowe>")


def wt_as_buyer():
    return (f"<DaneIdentyfikacyjne><NIP>{B.NIP}</NIP><Nazwa>{x(B.NAME)}</Nazwa></DaneIdentyfikacyjne>"
            f"<Adres><KodKraju>PL</KodKraju><AdresL1>{x(B.ADDR1)}</AdresL1><AdresL2>{x(B.ADDR2)}</AdresL2></Adres>"
            f"<JST>2</JST><GV>2</GV>")


# ------------------------------------------------------------------ sales invoice XML
def totals(lines):
    t = {"23": ZERO, "0 KR": ZERO, "np II": ZERO, "np I": ZERO}
    for l in lines:
        t[l["vat"]] = t.get(l["vat"], ZERO) + dec(l["net"])
    return t


def sales_xml(inv):
    lines = B.INVL[inv["id"]]
    cur = inv["currency"]
    t = totals(lines)
    vat = dec(inv["vat"])
    rate = dec(inv["nbp_rate"]) if cur == "EUR" else None
    created = B.dtm(inv["ksef_ts"]) - dt.timedelta(minutes=B.R("gen", inv["id"]).randint(3, 40))
    p = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<Faktura xmlns:etd="http://crd.gov.pl/xml/schematy/dziedzinowe/mf/2022/01/05/eD/DefinicjeTypy/" '
         f'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns="{NS}">',
         '<Naglowek><KodFormularza kodSystemowy="FA (3)" wersjaSchemy="1-0E">FA</KodFormularza>'
         f'<WariantFormularza>3</WariantFormularza><DataWytworzeniaFa>{utc(created)}</DataWytworzeniaFa>'
         '<SystemInfo>KursPlan TMS 7.2 – moduł KSeF</SystemInfo></Naglowek>',
         f"<Podmiot1>{party_wt()}</Podmiot1>",
         f"<Podmiot2>{party_client(inv['client'], inv['buyer_name'])}</Podmiot2>",
         "<Fa>", f"<KodWaluty>{cur}</KodWaluty>", f"<P_1>{inv['issue']}</P_1>", "<P_1M>Poznań</P_1M>",
         f"<P_2>{inv['id']}</P_2>"]
    sdates = sorted({l["service_date"] for l in lines if l["service_date"]})
    if inv["kind"] == "FV" and len(sdates) == 1:
        p.append(f"<P_6>{sdates[0]}</P_6>")
    elif inv["kind"] == "FV" and sdates:
        p.append(f"<OkresFa><P_6_Od>{sdates[0]}</P_6_Od><P_6_Do>{sdates[-1]}</P_6_Do></OkresFa>")
    if t["23"]:
        p.append(f"<P_13_1>{money(t['23'])}</P_13_1><P_14_1>{money(vat)}</P_14_1>")
        if cur == "EUR":
            p.append(f"<P_14_1W>{money(inv['vat_pln'])}</P_14_1W>")
    if t["0 KR"]:
        p.append(f"<P_13_6_1>{money(t['0 KR'])}</P_13_6_1>")
    if t["np II"]:
        p.append(f"<P_13_9>{money(t['np II'])}</P_13_9>")
    p.append(f"<P_15>{money(inv['gross'])}</P_15>")
    rc = "1" if t["np II"] else "2"
    p.append(f"<Adnotacje><P_16>2</P_16><P_17>2</P_17><P_18>{rc}</P_18><P_18A>2</P_18A><Zwolnienie><P_19N>1</P_19N>"
             "</Zwolnienie><NoweSrodkiTransportu><P_22N>1</P_22N></NoweSrodkiTransportu><P_23>2</P_23>"
             "<PMarzy><P_PMarzyN>1</P_PMarzyN></PMarzy></Adnotacje>")
    if inv["kind"] == "FK":
        src = B.INV_BY[inv["corrects"]]
        p.append("<RodzajFaktury>KOR</RodzajFaktury>")
        p.append(f"<PrzyczynaKorekty>{x(inv['note'])}</PrzyczynaKorekty><TypKorekty>2</TypKorekty>")
        p.append(f"<DaneFaKorygowanej><DataWystFaKorygowanej>{src['issue']}</DataWystFaKorygowanej>"
                 f"<NrFaKorygowanej>{src['id']}</NrFaKorygowanej><NrKSeF>1</NrKSeF>"
                 f"<NrKSeFFaKorygowanej>{src['ksef_no']}</NrKSeFFaKorygowanej></DaneFaKorygowanej>")
    else:
        p.append("<RodzajFaktury>VAT</RodzajFaktury>")
    if cur == "EUR":
        p.append(f"<DodatkowyOpis><Klucz>Kurs waluty</Klucz><Wartosc>Średni kurs NBP z dnia {d_pl(dd(inv['nbp_date']))}, "
                 f"tabela nr {inv['nbp_table']}: 1 EUR = {pl(rate, 4)} PLN</Wartosc></DodatkowyOpis>")
    if t["np II"]:
        p.append("<DodatkowyOpis><Klucz>Uwagi</Klucz><Wartosc>Odwrotne obciążenie – reverse charge (art. 28b ustawy o VAT, "
                 "art. 196 dyrektywy 2006/112/WE)</Wartosc></DodatkowyOpis>")
    if t["0 KR"]:
        p.append("<DodatkowyOpis><Klucz>Podstawa stawki 0%</Klucz><Wartosc>Art. 83 ust. 1 pkt 23 ustawy o VAT – "
                 "międzynarodowy transport towarów</Wartosc></DodatkowyOpis>")
    for l in lines:
        p.append("<FaWiersz>")
        p.append(f"<NrWierszaFa>{l['line']}</NrWierszaFa>")
        if l["service_date"]:
            p.append(f"<P_6A>{l['service_date']}</P_6A>")
        p.append(f"<P_7>{x(line_text(inv, l))}</P_7><P_8A>{unit_for(l)}</P_8A><P_8B>{l['qty']}</P_8B>"
                 f"<P_9A>{money(l['unit_net'])}</P_9A><P_11>{money(l['net'])}</P_11><P_12>{l['vat']}</P_12>")
        if cur == "EUR":
            p.append(f"<KursWaluty>{dec(inv['nbp_rate']):.4f}</KursWaluty>")
        p.append("</FaWiersz>")
    c = B.CUS[inv["client"]]
    acct = B.IBAN_EUR if cur == "EUR" else B.IBAN_PLN
    if c["term_basis"] == "documents":
        term = (f"<TerminPlatnosci><TerminOpis><Ilosc>{c['pay_days']}</Ilosc><Jednostka>dni</Jednostka>"
                "<ZdarzeniePoczatkowe>otrzymanie faktury wraz z oryginałem CMR</ZdarzeniePoczatkowe></TerminOpis>"
                "</TerminPlatnosci>")
    else:
        term = f"<TerminPlatnosci><Termin>{inv['due']}</Termin></TerminPlatnosci>"
    p.append(f"<Platnosc>{term}<FormaPlatnosci>6</FormaPlatnosci><RachunekBankowy><NrRB>{acct}</NrRB>"
             f"<SWIFT>{B.EMP['swift']}</SWIFT><NazwaBanku>{x(B.EMP['bank'])}</NazwaBanku></RachunekBankowy></Platnosc>")
    ords = [B.ORD_BY[o] for o in inv["orders"].split("|") if o]
    if ords:
        p.append("<WarunkiTransakcji>")
        for o in ords[:50]:
            p.append(f"<Zamowienia><DataZamowienia>{o['received']}</DataZamowienia>"
                     f"<NrZamowienia>{x(o['client_ref'])}</NrZamowienia></Zamowienia>")
        p.append("</WarunkiTransakcji>")
    p.append("</Fa>")
    p.append(f"<Stopka><Informacje><StopkaFaktury>{x(B.NAME)}, {x(B.EMP['court'])}, KRS {B.EMP['krs']}, kapitał "
             f"zakładowy 2 500 000,00 zł. {x(B.EMP['licence'])}.</StopkaFaktury></Informacje>"
             f"<Rejestry><KRS>{B.EMP['krs']}</KRS><REGON>{B.EMP['regon']}</REGON></Rejestry></Stopka>")
    p.append("</Faktura>")
    return ("\n".join(p) + "\n").encode("utf-8")


# ------------------------------------------------------------------ purchase invoice XML
def purchase_xml(pu):
    s = B.SUP[pu["supplier"]]
    lines = B.PURL[pu["id"]]
    issue = dd(pu["issue"])
    created = dt.datetime.combine(issue, dt.time(B.R("pgen", pu["id"]).randint(8, 16), B.R("pgen2", pu["id"]).randint(0, 59)))
    cur = pu["currency"]
    rate = None
    if cur == "EUR":
        k = issue - dt.timedelta(days=1)
        while k.isoformat() not in B.NBP:
            k -= dt.timedelta(days=1)
        rate = (k, *B.NBP[k.isoformat()])
    t = {"23": ZERO, "0": ZERO, "np": ZERO}
    for l in lines:
        t[l["vat"]] += dec(l["net"])
    vat = dec(pu["vat"])
    p = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<Faktura xmlns:etd="http://crd.gov.pl/xml/schematy/dziedzinowe/mf/2022/01/05/eD/DefinicjeTypy/" '
         f'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns="{NS}">',
         '<Naglowek><KodFormularza kodSystemowy="FA (3)" wersjaSchemy="1-0E">FA</KodFormularza>'
         f'<WariantFormularza>3</WariantFormularza><DataWytworzeniaFa>{utc(created)}</DataWytworzeniaFa>'
         f'<SystemInfo>{x(supplier_system(pu["supplier"]))}</SystemInfo></Naglowek>',
         f"<Podmiot1>{party_sup(s)}</Podmiot1>", f"<Podmiot2>{wt_as_buyer()}</Podmiot2>",
         "<Fa>", f"<KodWaluty>{cur}</KodWaluty>", f"<P_1>{pu['issue']}</P_1>", f"<P_1M>{x(s['city'])}</P_1M>",
         f"<P_2>{x(pu['number'])}</P_2>"]
    if t["23"]:
        p.append(f"<P_13_1>{money(t['23'])}</P_13_1><P_14_1>{money(vat)}</P_14_1>")
        if cur == "EUR":
            p.append(f"<P_14_1W>{money(vat * rate[2])}</P_14_1W>")
    if t["0"]:
        p.append(f"<P_13_6_1>{money(t['0'])}</P_13_6_1>")
    if t["np"]:
        p.append(f"<P_13_8>{money(t['np'])}</P_13_8>")
    p.append(f"<P_15>{money(pu['gross'])}</P_15>")
    p.append("<Adnotacje><P_16>2</P_16><P_17>2</P_17><P_18>2</P_18><P_18A>2</P_18A><Zwolnienie><P_19N>1</P_19N>"
             "</Zwolnienie><NoweSrodkiTransportu><P_22N>1</P_22N></NoweSrodkiTransportu><P_23>2</P_23>"
             "<PMarzy><P_PMarzyN>1</P_PMarzyN></PMarzy></Adnotacje><RodzajFaktury>VAT</RodzajFaktury>")
    if rate:
        p.append(f"<DodatkowyOpis><Klucz>Kurs</Klucz><Wartosc>NBP {rate[1]} z {d_pl(rate[0])}: {pl(rate[2], 4)}</Wartosc>"
                 "</DodatkowyOpis>")
    if pu["note"]:
        p.append(f"<DodatkowyOpis><Klucz>Uwagi</Klucz><Wartosc>{x(pu['note'])}</Wartosc></DodatkowyOpis>")
    for l in lines:
        p12 = {"23": "23", "0": "0 KR", "np": "np I"}[l["vat"]]
        p.append(f"<FaWiersz><NrWierszaFa>{l['line']}</NrWierszaFa><P_7>{x(l['text'])}</P_7><P_8A>usł.</P_8A>"
                 f"<P_8B>1</P_8B><P_9A>{money(l['net'])}</P_9A><P_11>{money(l['net'])}</P_11><P_12>{p12}</P_12>"
                 + (f"<KursWaluty>{rate[2]:.4f}</KursWaluty>" if rate else "") + "</FaWiersz>")
    p.append(f"<Platnosc><TerminPlatnosci><Termin>{pu['due']}</Termin></TerminPlatnosci><FormaPlatnosci>6</FormaPlatnosci>"
             f"<RachunekBankowy><NrRB>{s['iban']}</NrRB></RachunekBankowy></Platnosc>")
    p.append("</Fa></Faktura>")
    return ("\n".join(p) + "\n").encode("utf-8")


def supplier_system(code):
    return {"D01": "PaliwoNet Billing 3.1", "D02": "EuroMyto ERP", "D03": "LeasingSoft 12", "D04": "SAP S/4HANA",
            "D05": "Subiekt nexo PRO", "D06": "Subiekt nexo", "D07": "Lokator Billing", "D08": "Fakturownia",
            "D09": "TelNet BSS", "D10": "Energia Billing System", "D11": "Comarch ERP Optima",
            "D12": "Aplikacja Podatnika KSeF", "D13": "Comarch ERP Optima"}.get(
        code, "Aplikacja Podatnika KSeF" if code in ("P01", "P02", "P05") else "inFakt")


# ------------------------------------------------------------------ UPO
def upo_xml(sess, docs):
    """docs: list of (invoice row, xml bytes)."""
    r = B.R("upo", sess["id"])
    auth = base64.b64encode(hashlib.sha256(sess["id"].encode()).digest()).decode()
    p = ['<?xml version="1.0" encoding="UTF-8"?>', f'<Potwierdzenie xmlns="{UPO_NS}">',
         "<NazwaPodmiotuPrzyjmujacego>Ministerstwo Finansów</NazwaPodmiotuPrzyjmujacego>",
         f"<NumerReferencyjnySesji>{sess['id']}</NumerReferencyjnySesji>",
         f"<Uwierzytelnienie><IdKontekstu><Nip>{B.NIP}</Nip></IdKontekstu>"
         f"<SkrotDokumentuUwierzytelniajacego>{auth}</SkrotDokumentuUwierzytelniajacego></Uwierzytelnienie>",
         f"<OpisPotwierdzenia><Strona>1</Strona><LiczbaStron>1</LiczbaStron><ZakresDokumentowOd>1</ZakresDokumentowOd>"
         f"<ZakresDokumentowDo>{len(docs)}</ZakresDokumentowDo><CalkowitaLiczbaDokumentow>{len(docs)}"
         "</CalkowitaLiczbaDokumentow></OpisPotwierdzenia>",
         "<NazwaStrukturyLogicznej>FA(3)</NazwaStrukturyLogicznej><KodFormularza>FA (3)</KodFormularza>"]
    for inv, data in docs:
        ts = B.dtm(inv["ksef_ts"])
        h = base64.b64encode(hashlib.sha256(data).digest()).decode()
        p.append(f"<Dokument><NipSprzedawcy>{B.NIP}</NipSprzedawcy><NumerKSeFDokumentu>{inv['ksef_no']}"
                 f"</NumerKSeFDokumentu><NumerFaktury>{x(inv['id'])}</NumerFaktury><DataWystawieniaFaktury>{inv['issue']}"
                 f"</DataWystawieniaFaktury><DataPrzeslaniaDokumentu>{utc(ts - dt.timedelta(seconds=r.randint(3, 9)))}"
                 f"</DataPrzeslaniaDokumentu><DataNadaniaNumeruKSeF>{utc(ts)}</DataNadaniaNumeruKSeF>"
                 f"<SkrotDokumentu>{h}</SkrotDokumentu><TrybWysylki>Online</TrybWysylki></Dokument>")
    p.append("</Potwierdzenie>")
    return ("\n".join(p) + "\n").encode("utf-8")


# ------------------------------------------------------------------ PDF visualisation (sent by e-mail)
S = B.styles(8.2)


def _hdr(c, doc):
    c.setFont("Arial-Bold", 13)
    c.setFillColor(colors.HexColor("#1D3E6E"))
    c.drawString(18 * mm, 284 * mm, "WISŁOTRANS")
    c.setFont("Arial", 7)
    c.setFillColor(colors.HexColor("#444444"))
    c.drawString(18 * mm, 280.5 * mm, "LOGISTYKA · TRANSPORT KRAJOWY I MIĘDZYNARODOWY · MAGAZYNOWANIE")
    c.setStrokeColor(colors.HexColor("#1D3E6E"))
    c.setLineWidth(1.2)
    c.line(18 * mm, 278 * mm, 192 * mm, 278 * mm)
    c.setFont("Arial", 6.3)
    c.setFillColor(colors.HexColor("#666666"))
    c.drawCentredString(105 * mm, 12 * mm, f"{B.NAME} · {B.ADDR1}, {B.ADDR2} · NIP {B.NIP_F} · REGON {B.EMP['regon']} · "
                                           f"KRS {B.EMP['krs']}")
    c.drawCentredString(105 * mm, 9.6 * mm, f"Kapitał zakładowy 2 500 000,00 zł · {B.EMP['bank']} · {B.WEB}")


def invoice_pdf_bytes(inv):
    lines = B.INVL[inv["id"]]
    cur = inv["currency"]
    c = B.CUS[inv["client"]]
    title = "Faktura VAT" if inv["kind"] == "FV" else "Faktura korygująca"
    story = [Spacer(1, 4 * mm)]
    xml = sales_xml(inv)
    h = base64.urlsafe_b64encode(hashlib.sha256(xml).digest()).decode().rstrip("=")
    q = D.qr(f"{QR_URL}/{B.NIP}/{dd(inv['issue']).strftime('%d-%m-%Y')}/{h}", 26 * mm)
    head = Table([[[P(f"{title} nr {inv['id']}", "h1", S), P(f"Numer KSeF: {inv['ksef_no']}", "b", S),
                    P(f"Data wystawienia: {d_pl(dd(inv['issue']))}, Poznań", "n", S),
                    P(("Data wykonania usługi: " + (d_pl(dd(lines[0]['service_date'])) if len({l['service_date'] for l in lines}) == 1 and lines[0]['service_date']
                       else "wg pozycji (okres " + (inv['period'] or '') + ")")) if inv["kind"] == "FV" else
                      f"Do faktury {inv['corrects']} z dnia {d_pl(dd(B.INV_BY[inv['corrects']]['issue']))}, "
                      f"KSeF {B.INV_BY[inv['corrects']]['ksef_no']}", "n", S)],
                   [q, P("KOD I – weryfikacja faktury w KSeF", "xs", S)]]], colWidths=[140 * mm, 34 * mm])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story += [head, Spacer(1, 3 * mm)]
    buyer = [inv["buyer_name"], f"{c['street']}", f"{c['postal']} {c['city']}" + ("" if c["country"] == "PL" else f", {B.CC_NAME.get(c['country'], c['country'])}"),
             (f"NIP: {c['nip'][:3]}-{c['nip'][3:6]}-{c['nip'][6:8]}-{c['nip'][8:]}" if c["country"] == "PL" else f"VAT UE: {c['vat_id']}")]
    seller = [B.NAME, B.ADDR1, B.ADDR2, f"NIP: {B.NIP_F}", f"BDO: nie dotyczy · tel. {B.TEL}"]
    pt = Table([[P("Sprzedawca", "b", S), P("Nabywca", "b", S)],
                [P("\n".join(seller), "n", S), P("\n".join(buyer), "n", S)]], colWidths=[87 * mm, 87 * mm])
    pt.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story += [pt, Spacer(1, 4 * mm)]
    rows = [["Lp.", "Nazwa usługi", "J.m.", "Ilość", f"Cena netto [{cur}]", f"Wartość netto [{cur}]", "VAT"]]
    for l in lines:
        rows.append([l["line"], line_text(inv, l), unit_for(l), l["qty"], pl(dec(l["unit_net"])), pl(dec(l["net"])),
                     VAT_TXT[l["vat"]]])
    story.append(table(rows, [8 * mm, 96 * mm, 11 * mm, 10 * mm, 17 * mm, 20 * mm, 12 * mm], right=(3, 4, 5),
                       font_size=6.8, S=S, zebra=True))
    story.append(Spacer(1, 3 * mm))
    t = totals(lines)
    vat = dec(inv["vat"])
    srows = [["Stawka", f"Netto [{cur}]", f"VAT [{cur}]", f"Brutto [{cur}]"]]
    for k_, lab in (("23", "23%"), ("0 KR", "0%"), ("np II", "np. (odwrotne obciążenie)")):
        if t.get(k_):
            v = vat if k_ == "23" else ZERO
            srows.append([lab, pl(t[k_]), pl(v), pl(t[k_] + v)])
    srows.append(["Razem", pl(dec(inv["net"])), pl(vat), pl(dec(inv["gross"]))])
    story.append(KeepTogether([table(srows, [60 * mm, 38 * mm, 38 * mm, 38 * mm], right=(1, 2, 3), font_size=7.5, S=S,
                                     bold_rows=(-1,))]))
    story.append(Spacer(1, 2 * mm))
    gross = dec(inv["gross"])
    story.append(P(f"{'Do zapłaty' if gross >= 0 else 'Do zwrotu'}: {pl(abs(gross))} {cur}", "h3", S))
    story.append(P(f"Słownie: {B.slownie(abs(gross), cur)}", "n", S))
    if cur == "EUR":
        story.append(P(f"Przeliczenie wg średniego kursu NBP z dnia {d_pl(dd(inv['nbp_date']))} (tabela {inv['nbp_table']}): "
                       f"1 EUR = {pl(dec(inv['nbp_rate']), 4)} PLN. Netto w PLN: {pl(dec(inv['net_pln']))} zł"
                       + (f"; VAT w PLN: {pl(dec(inv['vat_pln']))} zł" if vat else "") + ".", "n", S))
    if t.get("np II"):
        story.append(P("Odwrotne obciążenie / Reverse charge / Steuerschuldnerschaft des Leistungsempfängers "
                       "(art. 28b ustawy o VAT; art. 196 dyrektywy 2006/112/WE).", "n", S))
    if t.get("0 KR"):
        story.append(P("Stawka 0% – art. 83 ust. 1 pkt 23 ustawy o VAT (międzynarodowy transport towarów).", "n", S))
    story.append(Spacer(1, 3 * mm))
    if c["term_basis"] == "documents":
        term = f"{c['pay_days']} dni od daty otrzymania faktury wraz z oryginałem CMR"
    else:
        term = f"{d_pl(dd(inv['due']))} ({c['pay_days']} dni)"
    story.append(kv([("Forma płatności:", "przelew"), ("Termin płatności:", term),
                     ("Rachunek:", B.fmt_iban(B.IBAN_EUR if cur == "EUR" else B.IBAN_PLN) + f" ({B.EMP['bank']}, SWIFT {B.EMP['swift']})")],
                    [32 * mm, 142 * mm], S=S))
    story.append(Spacer(1, 4 * mm))
    story.append(P("Faktura wystawiona w Krajowym Systemie e-Faktur (KSeF). Niniejszy wydruk jest wizualizacją faktury; "
                   "dokumentem jest plik XML o podanym numerze KSeF. Wystawił: dział rozliczeń "
                   f"({B.MAILBOX['rozliczenia']}).", "xs", S))
    return B.D.pdf_bytes(story, title=f"{title} {inv['id']}", author=B.NAME, creator="KursPlan TMS – wydruk faktury",
                         on_page=_hdr, margins=(18, 18, 22, 20), page_numbers="Strona {p} z {n}")


def pdf_name(inv):
    return D.fname(inv["id"].replace("/", "_")) + ".pdf"


# ------------------------------------------------------------------ run
def ym(d):
    return d[:7]


def run():
    n = 0
    xml_by = {}
    sel = B.INV
    if B.SAMPLE:
        want = []
        for pred in (lambda i: i["client"] == "K03" and i["kind"] == "FV",
                     lambda i: i["client"] == "K02" and i["kind"] == "FV",
                     lambda i: i["client"] == "K04" and i["kind"] == "FV",
                     lambda i: i["id"] == B.TRAPS["T12"]["refs"],
                     lambda i: i["kind"] == "FK",
                     lambda i: i["client"] == "K09"):
            want.append(next(i for i in B.INV if pred(i)))
        sel = want
    for inv in sel:
        data = sales_xml(inv)
        xml_by[inv["id"]] = data
        B.write(B.out(FOLDER, "Sprzedaż", ym(inv["issue"]), inv["ksef_no"] + ".xml"), data)
        n += 1
    for s in B.SESS:
        ids = s["invoices"].split("|")
        if B.SAMPLE and not any(i in xml_by for i in ids):
            continue
        docs = [(B.INV_BY[i], xml_by.get(i) or sales_xml(B.INV_BY[i])) for i in ids]
        B.write(B.out(FOLDER, "UPO", ym(s["date"]), f"UPO_{s['id']}.xml"), upo_xml(s, docs))
        n += 1
        if B.SAMPLE:
            break
    pur = B.PUR
    if B.SAMPLE:
        seen, pur = set(), []
        for p in B.PUR:
            if p["supplier"][:1] + ("x" if p["supplier"] in ("D01", "D02") else "") not in seen:
                seen.add(p["supplier"][:1] + ("x" if p["supplier"] in ("D01", "D02") else ""))
                pur.append(p)
    for p in pur:
        B.write(B.out(FOLDER, "Zakupy", ym(p["issue"]), p["ksef_no"] + ".xml"), purchase_xml(p))
        n += 1
    if B.SAMPLE:
        for inv in sel[:3] + sel[4:5]:
            B.write(B.out("_wizualizacje faktur (adjuntos de correo)", pdf_name(inv)), invoice_pdf_bytes(inv))
    return n
