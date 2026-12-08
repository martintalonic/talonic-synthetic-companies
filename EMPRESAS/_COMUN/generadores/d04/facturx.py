"""Factur-X: CII XML (profile EN 16931) and its embedding in a PDF as /EmbeddedFiles + /AF + XMP (PDF/A-3 structure).

The embedding is done with an incremental update written by hand (no extra library): the reportlab PDF is kept as is and
new objects (embedded file, file spec, names tree, XMP metadata, updated catalog) are appended with their own xref."""
import re
import zlib
from decimal import Decimal
from xml.sax.saxutils import escape

NS = ('xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100" '
      'xmlns:qdt="urn:un:unece:uncefact:data:standard:QualifiedDataType:100" '
      'xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100" '
      'xmlns:udt="urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100"')


def _a(x):
    return f"{Decimal(x):.2f}"


def _d(d):
    return f'<udt:DateTimeString format="102">{d.strftime("%Y%m%d")}</udt:DateTimeString>'


def _party(tag, p):
    """p: dict(name, siren or siret, scheme, vat, line1, cp, city, email)."""
    out = [f"<ram:{tag}>", f"<ram:Name>{escape(p['name'])}</ram:Name>"]
    if p.get("legal_id"):
        out.append(f'<ram:SpecifiedLegalOrganization><ram:ID schemeID="{p["scheme"]}">{p["legal_id"]}</ram:ID>'
                   f'<ram:TradingBusinessName>{escape(p.get("trading", p["name"]))}</ram:TradingBusinessName></ram:SpecifiedLegalOrganization>')
    out.append(f"<ram:PostalTradeAddress><ram:PostcodeCode>{p['cp']}</ram:PostcodeCode><ram:LineOne>{escape(p['line1'])}</ram:LineOne>"
               f"<ram:CityName>{escape(p['city'])}</ram:CityName><ram:CountryID>FR</ram:CountryID></ram:PostalTradeAddress>")
    if p.get("email"):
        out.append(f'<ram:URIUniversalCommunication><ram:URIID schemeID="EM">{p["email"]}</ram:URIID></ram:URIUniversalCommunication>')
    if p.get("vat"):
        out.append(f'<ram:SpecifiedTaxRegistration><ram:ID schemeID="VA">{p["vat"]}</ram:ID></ram:SpecifiedTaxRegistration>')
    out.append(f"</ram:{tag}>")
    return "".join(out)


def cii(*, number, type_code, issue, seller, buyer, lines, vat_groups, due, terms, iban=None, bic=None, buyer_ref="",
        order_ref="", contract_ref="", period=None, notes=(), preceding=None, payment_ref=None, debit_option=True):
    """lines: (id, name, qty, unit_code, price, line_total, vat_rate). vat_groups: (rate, basis, tax).
    Amounts are positive for credit notes (type 381)."""
    x = ['<?xml version="1.0" encoding="UTF-8"?>', f"<rsm:CrossIndustryInvoice {NS}>", "<rsm:ExchangedDocumentContext>"]
    if buyer_ref or order_ref:
        x.append("<ram:BusinessProcessSpecifiedDocumentContextParameter><ram:ID>A1</ram:ID></ram:BusinessProcessSpecifiedDocumentContextParameter>")
    x.append("<ram:GuidelineSpecifiedDocumentContextParameter><ram:ID>urn:cen.eu:en16931:2017</ram:ID>"
             "</ram:GuidelineSpecifiedDocumentContextParameter></rsm:ExchangedDocumentContext>")
    x.append(f"<rsm:ExchangedDocument><ram:ID>{escape(number)}</ram:ID><ram:TypeCode>{type_code}</ram:TypeCode>"
             f"<ram:IssueDateTime>{_d(issue)}</ram:IssueDateTime>")
    for code, txt in notes:
        x.append(f"<ram:IncludedNote><ram:Content>{escape(txt)}</ram:Content><ram:SubjectCode>{code}</ram:SubjectCode></ram:IncludedNote>")
    x.append("</rsm:ExchangedDocument><rsm:SupplyChainTradeTransaction>")
    for (lid, name, qty, unit, price, total, rate) in lines:
        x.append("<ram:IncludedSupplyChainTradeLineItem>"
                 f"<ram:AssociatedDocumentLineDocument><ram:LineID>{lid}</ram:LineID></ram:AssociatedDocumentLineDocument>"
                 f"<ram:SpecifiedTradeProduct><ram:Name>{escape(name)}</ram:Name></ram:SpecifiedTradeProduct>"
                 f"<ram:SpecifiedLineTradeAgreement><ram:NetPriceProductTradePrice><ram:ChargeAmount>{_a(price)}</ram:ChargeAmount>"
                 "</ram:NetPriceProductTradePrice></ram:SpecifiedLineTradeAgreement>"
                 f'<ram:SpecifiedLineTradeDelivery><ram:BilledQuantity unitCode="{unit}">{Decimal(qty):.4f}</ram:BilledQuantity>'
                 "</ram:SpecifiedLineTradeDelivery><ram:SpecifiedLineTradeSettlement><ram:ApplicableTradeTax>"
                 f"<ram:TypeCode>VAT</ram:TypeCode><ram:CategoryCode>{'S' if Decimal(rate) > 0 else 'E'}</ram:CategoryCode>"
                 f"<ram:RateApplicablePercent>{Decimal(rate) * 100:.2f}</ram:RateApplicablePercent></ram:ApplicableTradeTax>"
                 f"<ram:SpecifiedTradeSettlementLineMonetarySummation><ram:LineTotalAmount>{_a(total)}</ram:LineTotalAmount>"
                 "</ram:SpecifiedTradeSettlementLineMonetarySummation></ram:SpecifiedLineTradeSettlement>"
                 "</ram:IncludedSupplyChainTradeLineItem>")
    x.append("<ram:ApplicableHeaderTradeAgreement>")
    if buyer_ref:
        x.append(f"<ram:BuyerReference>{escape(buyer_ref)}</ram:BuyerReference>")
    x.append(_party("SellerTradeParty", seller))
    x.append(_party("BuyerTradeParty", buyer))
    if order_ref:
        x.append(f"<ram:BuyerOrderReferencedDocument><ram:IssuerAssignedID>{escape(order_ref)}</ram:IssuerAssignedID></ram:BuyerOrderReferencedDocument>")
    if contract_ref:
        x.append(f"<ram:ContractReferencedDocument><ram:IssuerAssignedID>{escape(contract_ref)}</ram:IssuerAssignedID></ram:ContractReferencedDocument>")
    x.append("</ram:ApplicableHeaderTradeAgreement><ram:ApplicableHeaderTradeDelivery/>")
    x.append("<ram:ApplicableHeaderTradeSettlement>")
    x.append(f"<ram:PaymentReference>{escape(payment_ref or number)}</ram:PaymentReference><ram:InvoiceCurrencyCode>EUR</ram:InvoiceCurrencyCode>")
    if iban:
        x.append(f"<ram:SpecifiedTradeSettlementPaymentMeans><ram:TypeCode>58</ram:TypeCode>"
                 f"<ram:PayeePartyCreditorFinancialAccount><ram:IBANID>{iban}</ram:IBANID></ram:PayeePartyCreditorFinancialAccount>"
                 + (f"<ram:PayeeSpecifiedCreditorFinancialInstitution><ram:BICID>{bic}</ram:BICID></ram:PayeeSpecifiedCreditorFinancialInstitution>" if bic else "")
                 + "</ram:SpecifiedTradeSettlementPaymentMeans>")
    tax_tot = Decimal(0)
    basis_tot = Decimal(0)
    for rate, basis, tax in vat_groups:
        tax_tot += Decimal(tax)
        basis_tot += Decimal(basis)
        x.append(f"<ram:ApplicableTradeTax><ram:CalculatedAmount>{_a(tax)}</ram:CalculatedAmount><ram:TypeCode>VAT</ram:TypeCode>"
                 + ("" if Decimal(rate) > 0 else "<ram:ExemptionReason>Exonération de TVA, article 261 C du CGI</ram:ExemptionReason>")
                 + f"<ram:BasisAmount>{_a(basis)}</ram:BasisAmount><ram:CategoryCode>{'S' if Decimal(rate) > 0 else 'E'}</ram:CategoryCode>"
                 + (f"<ram:DueDateTypeCode>{'5' if debit_option else '72'}</ram:DueDateTypeCode>" if Decimal(rate) > 0 else "")
                 + f"<ram:RateApplicablePercent>{Decimal(rate) * 100:.2f}</ram:RateApplicablePercent></ram:ApplicableTradeTax>")
    if period:
        x.append(f"<ram:BillingSpecifiedPeriod><ram:StartDateTime>{_d(period[0])}</ram:StartDateTime>"
                 f"<ram:EndDateTime>{_d(period[1])}</ram:EndDateTime></ram:BillingSpecifiedPeriod>")
    x.append(f"<ram:SpecifiedTradePaymentTerms><ram:Description>{escape(terms)}</ram:Description>"
             f"<ram:DueDateDateTime>{_d(due)}</ram:DueDateDateTime></ram:SpecifiedTradePaymentTerms>")
    x.append("<ram:SpecifiedTradeSettlementHeaderMonetarySummation>"
             f"<ram:LineTotalAmount>{_a(basis_tot)}</ram:LineTotalAmount><ram:TaxBasisTotalAmount>{_a(basis_tot)}</ram:TaxBasisTotalAmount>"
             f'<ram:TaxTotalAmount currencyID="EUR">{_a(tax_tot)}</ram:TaxTotalAmount>'
             f"<ram:GrandTotalAmount>{_a(basis_tot + tax_tot)}</ram:GrandTotalAmount>"
             f"<ram:DuePayableAmount>{_a(basis_tot + tax_tot)}</ram:DuePayableAmount>"
             "</ram:SpecifiedTradeSettlementHeaderMonetarySummation>")
    if preceding:
        x.append(f"<ram:InvoiceReferencedDocument><ram:IssuerAssignedID>{escape(preceding[0])}</ram:IssuerAssignedID>"
                 f"<ram:FormattedIssueDateTime><qdt:DateTimeString format=\"102\">{preceding[1].strftime('%Y%m%d')}</qdt:DateTimeString>"
                 "</ram:FormattedIssueDateTime></ram:InvoiceReferencedDocument>")
    x.append("</ram:ApplicableHeaderTradeSettlement></rsm:SupplyChainTradeTransaction></rsm:CrossIndustryInvoice>")
    # pretty-ish: one element per line for readability, deterministic
    s = "".join(x)
    s = re.sub(r"(</ram:[A-Za-z]+>|</rsm:[A-Za-z]+>|<ram:ApplicableHeaderTradeDelivery/>)", r"\1\n", s)
    s = s.replace("?>", "?>\n", 1).replace(f"<rsm:CrossIndustryInvoice {NS}>", f"<rsm:CrossIndustryInvoice {NS}>\n")
    return s.encode("utf-8")


XMP = """<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about="" xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/">
   <pdfaid:part>3</pdfaid:part>
   <pdfaid:conformance>B</pdfaid:conformance>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/">
   <dc:title><rdf:Alt><rdf:li xml:lang="x-default">{title}</rdf:li></rdf:Alt></dc:title>
   <dc:creator><rdf:Seq><rdf:li>{author}</rdf:li></rdf:Seq></dc:creator>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:xmp="http://ns.adobe.com/xap/1.0/">
   <xmp:CreatorTool>{tool}</xmp:CreatorTool>
   <xmp:CreateDate>{date}</xmp:CreateDate>
   <xmp:ModifyDate>{date}</xmp:ModifyDate>
  </rdf:Description>
  <rdf:Description rdf:about="" xmlns:pdfaExtension="http://www.aiim.org/pdfa/ns/extension/" xmlns:pdfaSchema="http://www.aiim.org/pdfa/ns/schema#" xmlns:pdfaProperty="http://www.aiim.org/pdfa/ns/property#">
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
   <fx:DocumentFileName>factur-x.xml</fx:DocumentFileName>
   <fx:Version>1.0</fx:Version>
   <fx:ConformanceLevel>EN 16931</fx:ConformanceLevel>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>"""


def embed(pdf, xml, when, title="", author="", tool="Pennylane"):
    """Append factur-x.xml to a reportlab PDF as an associated file (incremental update)."""
    m = re.search(rb"/Root (\d+) 0 R", pdf[pdf.rfind(b"trailer"):])
    root = int(m.group(1))
    info = re.search(rb"/Info (\d+) 0 R", pdf[pdf.rfind(b"trailer"):])
    idm = re.search(rb"/ID\s*(\[[^\]]*\])", pdf[pdf.rfind(b"trailer"):])
    size = int(re.search(rb"/Size (\d+)", pdf[pdf.rfind(b"trailer"):]).group(1))
    startxref = int(re.findall(rb"startxref\s+(\d+)", pdf)[-1])
    cat = re.search(rb"\n%d 0 obj\s*(<<.*?>>)\s*endobj" % root, pdf, re.S).group(1)
    inner = cat.strip()[2:-2]
    pdfdate = when.strftime("D:%Y%m%d%H%M%S+01'00'")
    isodate = when.strftime("%Y-%m-%dT%H:%M:%S+01:00")
    comp = zlib.compress(xml, 9)
    n_ef, n_fs, n_names, n_meta = size, size + 1, size + 2, size + 3
    xmp = XMP.format(title=escape(title), author=escape(author), tool=tool, date=isodate).encode("utf-8")
    objs = [
        (n_ef, b"<< /Type /EmbeddedFile /Subtype /text#2Fxml /Filter /FlateDecode /Params << /ModDate (" + pdfdate.encode()
         + b") /Size %d >> /Length %d >>\nstream\n" % (len(xml), len(comp)) + comp + b"\nendstream"),
        (n_fs, b"<< /Type /Filespec /F (factur-x.xml) /UF (factur-x.xml) /Desc (Factur-X Invoice) /AFRelationship /Data "
               b"/EF << /F %d 0 R /UF %d 0 R >> >>" % (n_ef, n_ef)),
        (n_names, b"<< /EmbeddedFiles << /Names [(factur-x.xml) %d 0 R] >> >>" % n_fs),
        (n_meta, b"<< /Type /Metadata /Subtype /XML /Length %d >>\nstream\n" % len(xmp) + xmp + b"\nendstream"),
        (root, b"<<" + inner + b" /Names %d 0 R /AF [%d 0 R] /Metadata %d 0 R >>" % (n_names, n_fs, n_meta)),
    ]
    out = bytearray(pdf)
    if not out.endswith(b"\n"):
        out += b"\n"
    offsets = {}
    for num, body in objs:
        offsets[num] = len(out)
        out += b"%d 0 obj\n" % num + body + b"\nendobj\n"
    xref_pos = len(out)
    out += b"xref\n"
    out += b"%d 1\n%010d 00000 n \n" % (root, offsets[root])
    out += b"%d 4\n" % size
    for num in (n_ef, n_fs, n_names, n_meta):
        out += b"%010d 00000 n \n" % offsets[num]
    out += b"trailer\n<< /Size %d /Root %d 0 R" % (size + 4, root)
    if info:
        out += b" /Info %s 0 R" % info.group(1)
    if idm:
        out += b" /ID " + idm.group(1)
    out += b" /Prev %d >>\nstartxref\n%d\n%%%%EOF\n" % (startxref, xref_pos)
    return bytes(out)


def extract(pdf):
    """Read back the embedded XML (used by the checks)."""
    m = re.search(rb"/Type /EmbeddedFile.*?/Length (\d+) >>\nstream\n", pdf, re.S)
    n = int(m.group(1))
    return zlib.decompress(pdf[m.end():m.end() + n])
