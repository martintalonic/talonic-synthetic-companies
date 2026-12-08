"""E-invoice XML (CII for XRechnung/ZUGFeRD, UBL for XRechnung) and Factur-X embedding into a PDF.

The invoice is described by a neutral dict built in einvoice.py:
  inv = {id, type (380/381/384/389), date, due, note[], buyer_ref, order_ref, despatch[], delivery_date,
         period (from, to) or None, prev (id, date) or None, customization, seller{...}, buyer{...},
         lines[{id, name, seller_id, buyer_id, qty, unit, price, net, cat, rate, order_line}],
         taxes[{cat, rate, basis, amount, reason}], net, tax, gross, payable, terms, skonto (days, pct) or None,
         iban, bic, bank, means (58 / 59), mandate}
Parties: {name, street, plz, city, country, vat, taxno, contact, tel, mail, register}"""
import re
import zlib
from decimal import Decimal

from lxml import etree

UNIT = {"Stk": "H87", "kg": "KGM", "Pos": "C62", "Paar": "PR", "Fass": "C62", "Kanister": "C62", "Monat": "MON"}
XR_CUST = "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
FX_CUST = "urn:cen.eu:en16931:2017"
PEPPOL = "urn:fdc:peppol.eu:2017:poacc:billing:01:1.0"

RSM = "urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"
RAM = "urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100"
UDT = "urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100"
QDT = "urn:un:unece:uncefact:data:standard:QualifiedDataType:100"
UBL = "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
CAC = "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
CBC = "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2"


def a2(x):
    return f"{Decimal(str(x)).quantize(Decimal('0.01')):.2f}"


def a4(x):
    v = Decimal(str(x)).quantize(Decimal("0.0001"))
    s = f"{v:.4f}"
    return s


def qn(x):
    v = Decimal(str(x))
    s = f"{v.normalize():f}"
    return s if "." in s or True else s


def ymd(d):
    return d.strftime("%Y%m%d")


def _e(parent, ns, tag, text=None, **attrs):
    el = etree.SubElement(parent, f"{{{ns}}}{tag}")
    for k, v in attrs.items():
        el.set(k, str(v))
    if text is not None:
        el.text = str(text)
    return el


def terms_text(inv):
    t = inv["terms"]
    if inv.get("skonto"):
        days, pct = inv["skonto"]
        t = t.rstrip() + f"\n#SKONTO#TAGE={days}#PROZENT={pct:.2f}#\n"
    return t


# ---------------------------------------------------------------- CII
def cii(inv):
    nsmap = {"rsm": RSM, "ram": RAM, "udt": UDT, "qdt": QDT}
    root = etree.Element(f"{{{RSM}}}CrossIndustryInvoice", nsmap=nsmap)
    ctx = _e(root, RSM, "ExchangedDocumentContext")
    if inv["customization"] == XR_CUST:
        _e(_e(ctx, RAM, "BusinessProcessSpecifiedDocumentContextParameter"), RAM, "ID", PEPPOL)
    _e(_e(ctx, RAM, "GuidelineSpecifiedDocumentContextParameter"), RAM, "ID", inv["customization"])
    doc = _e(root, RSM, "ExchangedDocument")
    _e(doc, RAM, "ID", inv["id"])
    _e(doc, RAM, "TypeCode", inv["type"])
    _e(_e(doc, RAM, "IssueDateTime"), UDT, "DateTimeString", ymd(inv["date"]), format="102")
    for n in inv.get("note", []):
        _e(_e(doc, RAM, "IncludedNote"), RAM, "Content", n)
    tx = _e(root, RSM, "SupplyChainTradeTransaction")
    for l in inv["lines"]:
        li = _e(tx, RAM, "IncludedSupplyChainTradeLineItem")
        _e(_e(li, RAM, "AssociatedDocumentLineDocument"), RAM, "LineID", l["id"])
        pr = _e(li, RAM, "SpecifiedTradeProduct")
        if l.get("seller_id"):
            _e(pr, RAM, "SellerAssignedID", l["seller_id"])
        if l.get("buyer_id"):
            _e(pr, RAM, "BuyerAssignedID", l["buyer_id"])
        _e(pr, RAM, "Name", l["name"])
        ag = _e(li, RAM, "SpecifiedLineTradeAgreement")
        if l.get("order_line") and inv.get("order_ref"):
            _e(_e(ag, RAM, "BuyerOrderReferencedDocument"), RAM, "LineID", l["order_line"])
        _e(_e(ag, RAM, "NetPriceProductTradePrice"), RAM, "ChargeAmount", a4(l["price"]))
        _e(_e(li, RAM, "SpecifiedLineTradeDelivery"), RAM, "BilledQuantity", qn(l["qty"]),
           unitCode=UNIT.get(l["unit"], "C62"))
        st = _e(li, RAM, "SpecifiedLineTradeSettlement")
        tt = _e(st, RAM, "ApplicableTradeTax")
        _e(tt, RAM, "TypeCode", "VAT")
        _e(tt, RAM, "CategoryCode", l["cat"])
        _e(tt, RAM, "RateApplicablePercent", a2(l["rate"]))
        _e(_e(st, RAM, "SpecifiedTradeSettlementLineMonetarySummation"), RAM, "LineTotalAmount", a2(l["net"]))
    ag = _e(tx, RAM, "ApplicableHeaderTradeAgreement")
    _e(ag, RAM, "BuyerReference", inv["buyer_ref"])
    for role, p in (("SellerTradeParty", inv["seller"]), ("BuyerTradeParty", inv["buyer"])):
        tp = _e(ag, RAM, role)
        _e(tp, RAM, "Name", p["name"])
        if p.get("register"):
            _e(_e(tp, RAM, "SpecifiedLegalOrganization"), RAM, "TradingBusinessName", p.get("short", p["name"]))
        if p.get("contact"):
            c = _e(tp, RAM, "DefinedTradeContact")
            _e(c, RAM, "PersonName", p["contact"])
            if p.get("tel"):
                _e(_e(c, RAM, "TelephoneUniversalCommunication"), RAM, "CompleteNumber", p["tel"])
            if p.get("mail"):
                _e(_e(c, RAM, "EmailURIUniversalCommunication"), RAM, "URIID", p["mail"])
        ad = _e(tp, RAM, "PostalTradeAddress")
        _e(ad, RAM, "PostcodeCode", p["plz"])
        _e(ad, RAM, "LineOne", p["street"])
        _e(ad, RAM, "CityName", p["city"])
        _e(ad, RAM, "CountryID", p["country"])
        if p.get("mail"):
            _e(_e(tp, RAM, "URIUniversalCommunication"), RAM, "URIID", p["mail"], schemeID="EM")
        if p.get("vat"):
            _e(_e(tp, RAM, "SpecifiedTaxRegistration"), RAM, "ID", p["vat"].replace(" ", ""), schemeID="VA")
        if p.get("taxno"):
            _e(_e(tp, RAM, "SpecifiedTaxRegistration"), RAM, "ID", p["taxno"], schemeID="FC")
    if inv.get("order_ref"):
        _e(_e(ag, RAM, "BuyerOrderReferencedDocument"), RAM, "IssuerAssignedID", inv["order_ref"])
    if inv.get("contract_ref"):
        _e(_e(ag, RAM, "ContractReferencedDocument"), RAM, "IssuerAssignedID", inv["contract_ref"])
    dl = _e(tx, RAM, "ApplicableHeaderTradeDelivery")
    if inv.get("delivery_date"):
        ev = _e(dl, RAM, "ActualDeliverySupplyChainEvent")
        _e(_e(ev, RAM, "OccurrenceDateTime"), UDT, "DateTimeString", ymd(inv["delivery_date"]), format="102")
    if inv.get("despatch"):
        _e(_e(dl, RAM, "DespatchAdviceReferencedDocument"), RAM, "IssuerAssignedID", inv["despatch"][0])
    se = _e(tx, RAM, "ApplicableHeaderTradeSettlement")
    _e(se, RAM, "PaymentReference", inv["id"])
    _e(se, RAM, "InvoiceCurrencyCode", "EUR")
    pm = _e(se, RAM, "SpecifiedTradeSettlementPaymentMeans")
    _e(pm, RAM, "TypeCode", inv["means"])
    if inv["means"] == "59":
        _e(_e(pm, RAM, "PayerPartyDebtorFinancialAccount"), RAM, "IBANID", inv["payer_iban"])
    elif inv.get("iban"):
        acc = _e(pm, RAM, "PayeePartyCreditorFinancialAccount")
        _e(acc, RAM, "IBANID", inv["iban"].replace(" ", ""))
        _e(acc, RAM, "AccountName", inv["seller"]["name"])
        if inv.get("bic"):
            _e(_e(pm, RAM, "PayeeSpecifiedCreditorFinancialInstitution"), RAM, "BICID", inv["bic"])
    for t in inv["taxes"]:
        tt = _e(se, RAM, "ApplicableTradeTax")
        _e(tt, RAM, "CalculatedAmount", a2(t["amount"]))
        _e(tt, RAM, "TypeCode", "VAT")
        if t.get("reason"):
            _e(tt, RAM, "ExemptionReason", t["reason"])
        _e(tt, RAM, "BasisAmount", a2(t["basis"]))
        _e(tt, RAM, "CategoryCode", t["cat"])
        _e(tt, RAM, "RateApplicablePercent", a2(t["rate"]))
    if inv.get("period"):
        bp = _e(se, RAM, "BillingSpecifiedPeriod")
        _e(_e(bp, RAM, "StartDateTime"), UDT, "DateTimeString", ymd(inv["period"][0]), format="102")
        _e(_e(bp, RAM, "EndDateTime"), UDT, "DateTimeString", ymd(inv["period"][1]), format="102")
    pt = _e(se, RAM, "SpecifiedTradePaymentTerms")
    _e(pt, RAM, "Description", terms_text(inv))
    _e(_e(pt, RAM, "DueDateDateTime"), UDT, "DateTimeString", ymd(inv["due"]), format="102")
    if inv["means"] == "59" and inv.get("mandate"):
        _e(pt, RAM, "DirectDebitMandateID", inv["mandate"])
    ms = _e(se, RAM, "SpecifiedTradeSettlementHeaderMonetarySummation")
    _e(ms, RAM, "LineTotalAmount", a2(inv["net"]))
    _e(ms, RAM, "TaxBasisTotalAmount", a2(inv["net"]))
    _e(ms, RAM, "TaxTotalAmount", a2(inv["tax"]), currencyID="EUR")
    _e(ms, RAM, "GrandTotalAmount", a2(inv["gross"]))
    _e(ms, RAM, "DuePayableAmount", a2(inv["payable"]))
    if inv.get("prev"):
        rd = _e(se, RAM, "InvoiceReferencedDocument")
        _e(rd, RAM, "IssuerAssignedID", inv["prev"][0])
        _e(_e(rd, RAM, "FormattedIssueDateTime"), QDT, "DateTimeString", ymd(inv["prev"][1]), format="102")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


# ---------------------------------------------------------------- UBL
def ubl(inv):
    nsmap = {None: UBL, "cac": CAC, "cbc": CBC}
    root = etree.Element(f"{{{UBL}}}Invoice", nsmap=nsmap)
    B = lambda p, t, v=None, **a: _e(p, CBC, t, v, **a)
    A = lambda p, t: _e(p, CAC, t)
    B(root, "CustomizationID", inv["customization"])
    B(root, "ProfileID", PEPPOL)
    B(root, "ID", inv["id"])
    B(root, "IssueDate", inv["date"].isoformat())
    B(root, "DueDate", inv["due"].isoformat())
    B(root, "InvoiceTypeCode", inv["type"])
    for n in inv.get("note", []):
        B(root, "Note", n)
    B(root, "DocumentCurrencyCode", "EUR")
    B(root, "BuyerReference", inv["buyer_ref"])
    if inv.get("period"):
        ip = A(root, "InvoicePeriod")
        B(ip, "StartDate", inv["period"][0].isoformat())
        B(ip, "EndDate", inv["period"][1].isoformat())
    if inv.get("order_ref"):
        B(A(root, "OrderReference"), "ID", inv["order_ref"])
    if inv.get("prev"):
        ir = A(A(root, "BillingReference"), "InvoiceDocumentReference")
        B(ir, "ID", inv["prev"][0])
        B(ir, "IssueDate", inv["prev"][1].isoformat())
    for d in inv.get("despatch", [])[:1]:
        B(A(root, "DespatchDocumentReference"), "ID", d)
    for role, p in (("AccountingSupplierParty", inv["seller"]), ("AccountingCustomerParty", inv["buyer"])):
        pty = A(A(root, role), "Party")
        B(pty, "EndpointID", p.get("mail") or "info@" + p.get("domain", "example.de"), schemeID="EM")
        B(A(pty, "PartyName"), "Name", p.get("short", p["name"]))
        ad = A(pty, "PostalAddress")
        B(ad, "StreetName", p["street"])
        B(ad, "CityName", p["city"])
        B(ad, "PostalZone", p["plz"])
        B(A(ad, "Country"), "IdentificationCode", p["country"])
        if p.get("vat"):
            ts = A(pty, "PartyTaxScheme")
            B(ts, "CompanyID", p["vat"].replace(" ", ""))
            B(A(ts, "TaxScheme"), "ID", "VAT")
        if p.get("taxno"):
            ts = A(pty, "PartyTaxScheme")
            B(ts, "CompanyID", p["taxno"])
            B(A(ts, "TaxScheme"), "ID", "FC")
        le = A(pty, "PartyLegalEntity")
        B(le, "RegistrationName", p["name"])
        if p.get("register"):
            B(le, "CompanyID", p["register"])
        if p.get("contact"):
            c = A(pty, "Contact")
            B(c, "Name", p["contact"])
            if p.get("tel"):
                B(c, "Telephone", p["tel"])
            if p.get("mail"):
                B(c, "ElectronicMail", p["mail"])
    if inv.get("delivery_date"):
        B(A(root, "Delivery"), "ActualDeliveryDate", inv["delivery_date"].isoformat())
    pm = A(root, "PaymentMeans")
    B(pm, "PaymentMeansCode", inv["means"])
    B(pm, "PaymentID", inv["id"])
    if inv["means"] == "59":
        md = A(pm, "PaymentMandate")
        B(md, "ID", inv.get("mandate", ""))
        B(A(md, "PayerFinancialAccount"), "ID", inv["payer_iban"])
    elif inv.get("iban"):
        fa = A(pm, "PayeeFinancialAccount")
        B(fa, "ID", inv["iban"].replace(" ", ""))
        B(fa, "Name", inv["seller"]["name"])
        if inv.get("bic"):
            B(A(fa, "FinancialInstitutionBranch"), "ID", inv["bic"])
    B(A(root, "PaymentTerms"), "Note", terms_text(inv))
    tt = A(root, "TaxTotal")
    B(tt, "TaxAmount", a2(inv["tax"]), currencyID="EUR")
    for t in inv["taxes"]:
        sub = A(tt, "TaxSubtotal")
        B(sub, "TaxableAmount", a2(t["basis"]), currencyID="EUR")
        B(sub, "TaxAmount", a2(t["amount"]), currencyID="EUR")
        cat = A(sub, "TaxCategory")
        B(cat, "ID", t["cat"])
        B(cat, "Percent", a2(t["rate"]))
        if t.get("reason"):
            B(cat, "TaxExemptionReason", t["reason"])
        B(A(cat, "TaxScheme"), "ID", "VAT")
    lm = A(root, "LegalMonetaryTotal")
    B(lm, "LineExtensionAmount", a2(inv["net"]), currencyID="EUR")
    B(lm, "TaxExclusiveAmount", a2(inv["net"]), currencyID="EUR")
    B(lm, "TaxInclusiveAmount", a2(inv["gross"]), currencyID="EUR")
    B(lm, "PayableAmount", a2(inv["payable"]), currencyID="EUR")
    for l in inv["lines"]:
        il = A(root, "InvoiceLine")
        B(il, "ID", l["id"])
        B(il, "InvoicedQuantity", qn(l["qty"]), unitCode=UNIT.get(l["unit"], "C62"))
        B(il, "LineExtensionAmount", a2(l["net"]), currencyID="EUR")
        if l.get("order_line") and inv.get("order_ref"):
            B(A(il, "OrderLineReference"), "LineID", l["order_line"])
        it = A(il, "Item")
        B(it, "Name", l["name"])
        if l.get("buyer_id"):
            B(A(it, "BuyersItemIdentification"), "ID", l["buyer_id"])
        if l.get("seller_id"):
            B(A(it, "SellersItemIdentification"), "ID", l["seller_id"])
        ct = A(it, "ClassifiedTaxCategory")
        B(ct, "ID", l["cat"])
        B(ct, "Percent", a2(l["rate"]))
        B(A(ct, "TaxScheme"), "ID", "VAT")
        B(A(il, "Price"), "PriceAmount", a4(l["price"]), currencyID="EUR")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True)


# ---------------------------------------------------------------- Factur-X / ZUGFeRD embedding
def _pdfstr(s):
    return "(" + s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") + ")"


def xmp(title, author, when, conformance="EN 16931", version="1.0", fname_="factur-x.xml"):
    ts = when.strftime("%Y-%m-%dT%H:%M:%S+01:00")
    from xml.sax.saxutils import escape
    return f"""<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about="" xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/">
   <pdfaid:part>3</pdfaid:part>
   <pdfaid:conformance>B</pdfaid:conformance>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/">
   <dc:title><rdf:Alt><rdf:li xml:lang="x-default">{escape(title)}</rdf:li></rdf:Alt></dc:title>
   <dc:creator><rdf:Seq><rdf:li>{escape(author)}</rdf:li></rdf:Seq></dc:creator>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:xmp="http://ns.adobe.com/xap/1.0/">
   <xmp:CreateDate>{ts}</xmp:CreateDate>
   <xmp:ModifyDate>{ts}</xmp:ModifyDate>
   <xmp:MetadataDate>{ts}</xmp:MetadataDate>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:pdf="http://ns.adobe.com/pdf/1.3/">
   <pdf:Producer>{escape(author)}</pdf:Producer>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:pdfaExtension="http://www.aiim.org/pdfa/ns/extension/"
    xmlns:pdfaSchema="http://www.aiim.org/pdfa/ns/schema#" xmlns:pdfaProperty="http://www.aiim.org/pdfa/ns/property#">
   <pdfaExtension:schemas><rdf:Bag><rdf:li rdf:parseType="Resource">
    <pdfaSchema:schema>Factur-X PDFA Extension Schema</pdfaSchema:schema>
    <pdfaSchema:namespaceURI>urn:factur-x:pdfa:CrossIndustryDocument:invoice:1p0#</pdfaSchema:namespaceURI>
    <pdfaSchema:prefix>fx</pdfaSchema:prefix>
    <pdfaSchema:property><rdf:Seq>
     <rdf:li rdf:parseType="Resource"><pdfaProperty:name>DocumentFileName</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>The name of the embedded XML document</pdfaProperty:description></rdf:li>
     <rdf:li rdf:parseType="Resource"><pdfaProperty:name>DocumentType</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>The type of the hybrid document in capital letters, e.g. INVOICE or ORDER</pdfaProperty:description></rdf:li>
     <rdf:li rdf:parseType="Resource"><pdfaProperty:name>Version</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>The actual version of the standard applying to the embedded XML document</pdfaProperty:description></rdf:li>
     <rdf:li rdf:parseType="Resource"><pdfaProperty:name>ConformanceLevel</pdfaProperty:name><pdfaProperty:valueType>Text</pdfaProperty:valueType><pdfaProperty:category>external</pdfaProperty:category><pdfaProperty:description>The conformance level of the embedded XML document</pdfaProperty:description></rdf:li>
    </rdf:Seq></pdfaSchema:property>
   </rdf:li></rdf:Bag></pdfaExtension:schemas>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:fx="urn:factur-x:pdfa:CrossIndustryDocument:invoice:1p0#">
   <fx:DocumentType>INVOICE</fx:DocumentType>
   <fx:DocumentFileName>{fname_}</fx:DocumentFileName>
   <fx:Version>{version}</fx:Version>
   <fx:ConformanceLevel>{conformance}</fx:ConformanceLevel>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>""".encode("utf-8")


def embed_facturx(pdf, xml, when, title="", author="", name="factur-x.xml", desc="Factur-X/ZUGFeRD-Rechnung"):
    """Append an incremental update to a classic-xref PDF: embedded XML (AFRelationship Alternative), /AF and
    /Names on the catalog, XMP metadata with PDF/A-3 and fx: extension schema."""
    tail = pdf[-2048:]
    startxref = int(re.findall(rb"startxref\s+(\d+)", tail)[-1])
    trailer = pdf[pdf.rfind(b"trailer"):]
    root_n = int(re.search(rb"/Root\s+(\d+)\s+0\s+R", trailer).group(1))
    size = int(re.search(rb"/Size\s+(\d+)", trailer).group(1))
    info = re.search(rb"/Info\s+(\d+\s+0\s+R)", trailer)
    idm = re.search(rb"/ID\s*(\[[^\]]*\])", trailer)
    m = re.search(rb"(?<![0-9])%d 0 obj\s*(<<.*?>>)\s*endobj" % root_n, pdf, re.S)
    cat = m.group(1)
    cat = cat[: cat.rfind(b">>")]
    ef, fs, md = size, size + 1, size + 2
    mod = "D:" + when.strftime("%Y%m%d%H%M%S") + "+01'00'"
    objs = {}
    objs[ef] = (b"<< /Type /EmbeddedFile /Subtype /text#2Fxml /Params << /Size %d /ModDate %s >> /Length %d >>\nstream\n"
                % (len(xml), _pdfstr(mod).encode(), len(xml)) + xml + b"\nendstream")
    objs[fs] = ("<< /Type /Filespec /F %s /UF %s /Desc %s /AFRelationship /Alternative /EF << /F %d 0 R /UF %d 0 R >> >>"
                % (_pdfstr(name), _pdfstr(name), _pdfstr(desc), ef, ef)).encode()
    meta = xmp(title, author, when, fname_=name)
    objs[md] = b"<< /Type /Metadata /Subtype /XML /Length %d >>\nstream\n" % len(meta) + meta + b"\nendstream"
    objs[root_n] = (cat + b" /Names << /EmbeddedFiles << /Names [%s %d 0 R] >> >> /AF [%d 0 R] /Metadata %d 0 R >>"
                    % (_pdfstr(name).encode(), fs, fs, md))
    buf = bytearray(pdf)
    if not buf.endswith(b"\n"):
        buf += b"\n"
    offs = {}
    for n in (ef, fs, md, root_n):
        offs[n] = len(buf)
        buf += b"%d 0 obj\n" % n + objs[n] + b"\nendobj\n"
    xref = len(buf)
    buf += b"xref\n0 1\n0000000000 65535 f \n"
    buf += b"%d 1\n%010d 00000 n \n" % (root_n, offs[root_n])
    buf += b"%d 3\n" % ef + b"".join(b"%010d 00000 n \n" % offs[n] for n in (ef, fs, md))
    tr = b"<< /Size %d /Root %d 0 R /Prev %d" % (md + 1, root_n, startxref)
    if info:
        tr += b" /Info " + info.group(1)
    if idm:
        tr += b" /ID " + idm.group(1)
    tr += b" >>"
    buf += b"trailer\n" + tr + b"\nstartxref\n%d\n%%%%EOF\n" % xref
    return bytes(buf)


def extract_embedded(pdf):
    """Read back the embedded XML (test helper)."""
    m = re.search(rb"/Type /EmbeddedFile.*?/Length (\d+) >>\nstream\n", pdf, re.S)
    n = int(m.group(1))
    return pdf[m.end(): m.end() + n]
