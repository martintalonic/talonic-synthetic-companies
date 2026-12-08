"""NF-e received from material suppliers: the authorised XML (nfeProc 4.00) and the DANFE.

Most DANFEs come by email from the supplier's system (clean PDF); some are the paper copy that came with the truck,
stamped and signed by the site storekeeper and scanned; about 15% of the NF-e have no DANFE at all (only the XML).
A cancelled NF-e also has its cancellation event (procEventoNFe 110111)."""
import base64
import hashlib
import os
from decimal import Decimal
from xml.sax.saxutils import escape

from reportlab.lib.units import mm

from . import layout as L
from .base import (D, Out, FISCAL, NFE, NFEI, PC, OBRAS, FORN, EMP, CNPJ, RAZAO, DOMAIN, R, dd, money, brl, fd,
                   digits, ZERO, P, TODAY, obra_short)
from .nfse import _addr_split

MUN = {"Belo Horizonte": "3106200", "Contagem": "3118601", "Igarapé": "3130101", "Betim": "3106705", "Sabará": "3156700",
       "Santa Luzia": "3157807", "Ribeirão das Neves": "3154606"}
NATOP = "VENDA DE MERCADORIA"
STOREKEEPER = {"OB-201": "x04", "OB-202": "x05", "OB-203": "x02", "OB-198": "x08"}


def _v(x, n=2):
    return f"{Decimal(x):.{n}f}"


def _b64(*k, n=28):
    return base64.b64encode(hashlib.sha256("|".join(map(str, k)).encode()).digest()).decode()[:n] + "="


def hora(n):
    r = R("nfehora", n["chave"])
    return r.randint(7, 17), r.randint(0, 59), r.randint(0, 59)


def is_scan(n):
    return R("nfescan", n["chave"]).random() < 0.18 or n["trap"] == "obra_errada"


def has_pdf(n):
    if n["trap"] in ("obra_errada", "preco_aco", "cancelada", "cancelada_substituta", "sem_pedido", "qtd_maior",
                     "preco_porcelanato", "preco_cimento"):
        return True
    return R("nfepdf", n["chave"]).random() >= 0.15


def data(n):
    f = FORN[n["fornecedor"]]
    pc = PC.get(n["pc"]) if n["pc"] else None
    oid_ent = n["obra_entrega"]
    ob = OBRAS[oid_ent]
    items = NFEI[n["chave"]]
    emis = dd(n["data_emissao"])
    h, mi, s = hora(n)
    crt3 = f["crt"] == "3"
    vprod = money(n["valor_produtos"])
    vfrete = money(n["frete"])
    vicms = money(n["icms"])
    dets = []
    acc_frete = ZERO
    for k, i in enumerate(items):
        vp = money(i["total"])
        fr = (vfrete * vp / vprod).quantize(Decimal("0.01")) if vfrete and k < len(items) - 1 else (vfrete - acc_frete if vfrete else ZERO)
        acc_frete += fr
        bc = vp + fr
        dets.append({"i": i, "vprod": vp, "frete": fr, "bc": bc, "icms": (bc * Decimal("0.18")).quantize(Decimal("0.01")) if crt3 else ZERO,
                     "pis": (vp * Decimal("0.0165")).quantize(Decimal("0.01")) if crt3 else ZERO,
                     "cofins": (vp * Decimal("0.076")).quantize(Decimal("0.01")) if crt3 else ZERO})
    if crt3 and dets:  # line ICMS adds up to the header
        diff = vicms - sum(x["icms"] for x in dets)
        dets[-1]["icms"] += diff
    cond = pc["condicao_pagamento"] if pc else "28 ddl"
    dups = []
    total = money(n["valor_nf"])
    if cond.startswith("28/56"):
        parts = [(28, total / 2), (56, total - (total / 2).quantize(Decimal("0.01")))]
    elif cond.startswith("30/60/90"):
        a = (total / 3).quantize(Decimal("0.01"))
        parts = [(30, a), (60, a), (90, total - 2 * a)]
    elif cond.startswith("30/60"):
        a = (total / 2).quantize(Decimal("0.01"))
        parts = [(30, a), (60, total - a)]
    else:
        parts = [(28 if "28" in cond else 30, total)]
    import datetime as dt
    for k, (days, val) in enumerate(parts):
        dups.append((f"{k + 1:03d}", emis + dt.timedelta(days=days), Decimal(val).quantize(Decimal("0.01"))))
    nprot = f"131{emis.year % 100:02d}{R('prot', n['chave']).randint(1000000000, 9999999999)}"
    return {"n": n, "f": f, "pc": pc, "ob": ob, "dets": dets, "emis": emis, "hora": (h, mi, s), "vprod": vprod,
            "vfrete": vfrete, "vicms": vicms, "vnf": total, "dups": dups, "nprot": nprot, "crt3": crt3,
            "pis": sum(x["pis"] for x in dets), "cofins": sum(x["cofins"] for x in dets)}


def infcpl(d):
    n, pc, ob = d["n"], d["pc"], d["ob"]
    parts = []
    if pc:
        parts.append(f"PEDIDO DE COMPRA N. {pc['pc']}")
    parts.append(f"ENTREGA NA OBRA: {D.safe(ob['nome']).upper()} - {D.safe(ob['endereco']).upper()} - BELO HORIZONTE/MG")
    if n["fornecedor"] == "F01":
        r = R("romaneio", n["chave"])
        q = sum(Decimal(x["i"]["quantidade"]) for x in d["dets"])
        trucks = max(1, int((q / 8).to_integral_value(rounding="ROUND_CEILING")))
        nums = [f"{r.randint(60000, 99999)}" for _ in range(min(trucks, 40))]
        parts.append(f"CONCRETAGEM {D.safe(n['nota'].replace('concretagem: ', '')).upper()} - {trucks} BETONEIRAS - NOTAS DE REMESSA: {', '.join(nums)}")
        parts.append("INCLUSO SERVICO DE BOMBEAMENTO")
    if not d["crt3"]:
        parts.append("DOCUMENTO EMITIDO POR ME OU EPP OPTANTE PELO SIMPLES NACIONAL. NAO GERA DIREITO A CREDITO FISCAL DE IPI.")
    else:
        parts.append(f"ICMS INCLUSO NO PRECO. VALOR APROXIMADO DOS TRIBUTOS: R$ {D.num(d['vicms'] + d['pis'] + d['cofins'])} (LEI 12.741/2012)")
    parts.append("BOLETO BANCARIO ENVIADO POR E-MAIL")
    return " | ".join(parts)


# ------------------------------------------------------------------ XML
def xml(d):
    e = lambda s: escape(D.safe(str(s)) if False else str(s))  # noqa: E731
    n, f, ob = d["n"], d["f"], d["ob"]
    ch = n["chave"]
    h, mi, s = d["hora"]
    dhemi = f"{d['emis'].isoformat()}T{h:02d}:{mi:02d}:{s:02d}-03:00"
    flgr, fnro, fcomp, fbairro = _addr_split(f["endereco"])
    elgr, enro, ecomp, ebairro = _addr_split(EMP["endereco"])
    olgr, onro, ocomp, obairro = _addr_split(ob["endereco"])
    dets = []
    for k, x in enumerate(d["dets"]):
        i = x["i"]
        q = Decimal(i["quantidade"])
        if d["crt3"]:
            icms = (f"<ICMS><ICMS00><orig>0</orig><CST>00</CST><modBC>3</modBC><vBC>{_v(x['bc'])}</vBC><pICMS>18.0000</pICMS>"
                    f"<vICMS>{_v(x['icms'])}</vICMS></ICMS00></ICMS>")
            pis = (f"<PIS><PISAliq><CST>01</CST><vBC>{_v(x['vprod'])}</vBC><pPIS>1.6500</pPIS><vPIS>{_v(x['pis'])}</vPIS></PISAliq></PIS>"
                   f"<COFINS><COFINSAliq><CST>01</CST><vBC>{_v(x['vprod'])}</vBC><pCOFINS>7.6000</pCOFINS><vCOFINS>{_v(x['cofins'])}</vCOFINS></COFINSAliq></COFINS>")
        else:
            icms = "<ICMS><ICMSSN102><orig>0</orig><CSOSN>102</CSOSN></ICMSSN102></ICMS>"
            pis = ("<PIS><PISOutr><CST>99</CST><vBC>0.00</vBC><pPIS>0.0000</pPIS><vPIS>0.00</vPIS></PISOutr></PIS>"
                   "<COFINS><COFINSOutr><CST>99</CST><vBC>0.00</vBC><pCOFINS>0.0000</pCOFINS><vCOFINS>0.00</vCOFINS></COFINSOutr></COFINS>")
        ped = f"<xPed>{d['pc']['pc']}</xPed><nItemPed>{int(i['seq']):06d}</nItemPed>" if d["pc"] else ""
        fr = f"<vFrete>{_v(x['frete'])}</vFrete>" if x["frete"] else ""
        dets.append(
            f"<det nItem=\"{k + 1}\"><prod><cProd>{i['insumo']}{R('cprod', f['code'], i['insumo']).randint(10, 99)}</cProd>"
            f"<cEAN>SEM GTIN</cEAN><xProd>{e(i['descricao'])}</xProd><NCM>{i['ncm']}</NCM><CFOP>{i['cfop']}</CFOP>"
            f"<uCom>{i['unidade'].upper()}</uCom><qCom>{_v(q, 4)}</qCom><vUnCom>{_v(i['preco_unitario'], 10)}</vUnCom>"
            f"<vProd>{_v(x['vprod'])}</vProd><cEANTrib>SEM GTIN</cEANTrib><uTrib>{i['unidade'].upper()}</uTrib>"
            f"<qTrib>{_v(q, 4)}</qTrib><vUnTrib>{_v(i['preco_unitario'], 10)}</vUnTrib>{fr}<indTot>1</indTot>{ped}</prod>"
            f"<imposto><vTotTrib>{_v(x['icms'] + x['pis'] + x['cofins'])}</vTotTrib>{icms}{pis}</imposto></det>")
    dups = "".join(f"<dup><nDup>{a}</nDup><dVenc>{b.isoformat()}</dVenc><vDup>{_v(c)}</vDup></dup>" for a, b, c in d["dups"])
    modfrete = "0" if d["vfrete"] else ("0" if f["code"] in ("F01", "F02", "F04") else "0")
    entrega = (f"<entrega><CNPJ>{digits(CNPJ)}</CNPJ><xNome>{e(RAZAO)} - OBRA {e(D.safe(ob['nome']).upper())}</xNome>"
               f"<xLgr>{e(olgr)}</xLgr><nro>{e(onro)}</nro><xBairro>{e(obairro)}</xBairro><cMun>3106200</cMun>"
               f"<xMun>Belo Horizonte</xMun><UF>MG</UF><CEP>{digits(ob['cep'])}</CEP></entrega>")
    body = (
        f"<infNFe Id=\"NFe{ch}\" versao=\"4.00\"><ide><cUF>31</cUF><cNF>{ch[35:43]}</cNF><natOp>{NATOP}</natOp><mod>55</mod>"
        f"<serie>{int(n['serie'])}</serie><nNF>{int(n['numero'])}</nNF><dhEmi>{dhemi}</dhEmi><dhSaiEnt>{dhemi}</dhSaiEnt>"
        f"<tpNF>1</tpNF><idDest>1</idDest><cMunFG>{MUN[f['cidade']]}</cMunFG><tpImp>1</tpImp><tpEmis>1</tpEmis>"
        f"<cDV>{ch[-1]}</cDV><tpAmb>1</tpAmb><finNFe>1</finNFe><indFinal>1</indFinal><indPres>9</indPres><procEmi>0</procEmi>"
        f"<verProc>{R('verproc', f['code']).choice(['Bling 4.0', 'SAP B1 10.0', 'TOTVS Protheus 12', 'Sankhya OM 4.3', 'Emissor ERP 3.2'])}</verProc></ide>"
        f"<emit><CNPJ>{digits(f['cnpj'])}</CNPJ><xNome>{e(f['razao_social'])}</xNome><xFant>{e(f['nome_fantasia'])}</xFant>"
        f"<enderEmit><xLgr>{e(flgr)}</xLgr><nro>{e(fnro)}</nro><xBairro>{e(fbairro)}</xBairro><cMun>{MUN[f['cidade']]}</cMun>"
        f"<xMun>{e(f['cidade'])}</xMun><UF>MG</UF><CEP>{digits(f['cep'])}</CEP><cPais>1058</cPais><xPais>BRASIL</xPais></enderEmit>"
        f"<IE>{digits(f['ie'])}</IE><CRT>{f['crt']}</CRT></emit>"
        f"<dest><CNPJ>{digits(CNPJ)}</CNPJ><xNome>{e(RAZAO.upper())}</xNome><enderDest><xLgr>{e(elgr)}</xLgr><nro>{e(enro)}</nro>"
        f"<xCpl>{e(ecomp)}</xCpl><xBairro>{e(ebairro)}</xBairro><cMun>3106200</cMun><xMun>Belo Horizonte</xMun><UF>MG</UF>"
        f"<CEP>{digits(EMP['cep'])}</CEP><cPais>1058</cPais><xPais>BRASIL</xPais><fone>{digits(EMP['telefone'])}</fone></enderDest>"
        f"<indIEDest>9</indIEDest><email>financeiro@{DOMAIN}</email></dest>{entrega}"
        + "".join(dets) +
        f"<total><ICMSTot><vBC>{_v(d['vprod'] + d['vfrete'] if d['crt3'] else 0)}</vBC><vICMS>{_v(d['vicms'])}</vICMS>"
        f"<vICMSDeson>0.00</vICMSDeson><vFCP>0.00</vFCP><vBCST>0.00</vBCST><vST>0.00</vST><vFCPST>0.00</vFCPST>"
        f"<vFCPSTRet>0.00</vFCPSTRet><vProd>{_v(d['vprod'])}</vProd><vFrete>{_v(d['vfrete'])}</vFrete><vSeg>0.00</vSeg>"
        f"<vDesc>0.00</vDesc><vII>0.00</vII><vIPI>0.00</vIPI><vIPIDevol>0.00</vIPIDevol><vPIS>{_v(d['pis'])}</vPIS>"
        f"<vCOFINS>{_v(d['cofins'])}</vCOFINS><vOutro>0.00</vOutro><vNF>{_v(d['vnf'])}</vNF>"
        f"<vTotTrib>{_v(d['vicms'] + d['pis'] + d['cofins'])}</vTotTrib></ICMSTot></total>"
        f"<transp><modFrete>{modfrete}</modFrete><vol><qVol>1</qVol><esp>DIVERSOS</esp></vol></transp>"
        f"<cobr><fat><nFat>{int(n['numero'])}</nFat><vOrig>{_v(d['vnf'])}</vOrig><vDesc>0.00</vDesc><vLiq>{_v(d['vnf'])}</vLiq></fat>{dups}</cobr>"
        f"<pag><detPag><indPag>1</indPag><tPag>15</tPag><vPag>{_v(d['vnf'])}</vPag></detPag></pag>"
        f"<infAdic><infCpl>{e(infcpl(d))}</infCpl></infAdic></infNFe>")
    sig = (f"<Signature xmlns=\"http://www.w3.org/2000/09/xmldsig#\"><SignedInfo><CanonicalizationMethod "
           f"Algorithm=\"http://www.w3.org/TR/2001/REC-xml-c14n-20010315\"/><SignatureMethod Algorithm=\"http://www.w3.org/2000/09/xmldsig#rsa-sha1\"/>"
           f"<Reference URI=\"#NFe{ch}\"><Transforms><Transform Algorithm=\"http://www.w3.org/2000/09/xmldsig#enveloped-signature\"/>"
           f"<Transform Algorithm=\"http://www.w3.org/TR/2001/REC-xml-c14n-20010315\"/></Transforms><DigestMethod "
           f"Algorithm=\"http://www.w3.org/2000/09/xmldsig#sha1\"/><DigestValue>{_b64('dig', ch)}</DigestValue></Reference>"
           f"</SignedInfo><SignatureValue>{''.join(_b64('sig', ch, k, n=43) for k in range(8))}</SignatureValue>"
           f"<KeyInfo><X509Data><X509Certificate>{''.join(_b64('cert', f['cnpj'], k, n=43) for k in range(12))}</X509Certificate>"
           f"</X509Data></KeyInfo></Signature>")
    hp, mp, sp = h, min(59, mi + 1), s
    prot = (f"<protNFe versao=\"4.00\"><infProt><tpAmb>1</tpAmb><verAplic>MG-NFE-4.0.12</verAplic><chNFe>{ch}</chNFe>"
            f"<dhRecbto>{d['emis'].isoformat()}T{hp:02d}:{mp:02d}:{sp:02d}-03:00</dhRecbto><nProt>{d['nprot']}</nProt>"
            f"<digVal>{_b64('dig', ch)}</digVal><cStat>100</cStat><xMotivo>Autorizado o uso da NF-e</xMotivo></infProt></protNFe>")
    return ("<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
            f"<nfeProc xmlns=\"http://www.portalfiscal.inf.br/nfe\" versao=\"4.00\"><NFe>{body}{sig}</NFe>{prot}</nfeProc>")


def cancel_event_xml(n, when):
    ch = n["chave"]
    f = FORN[n["fornecedor"]]
    nprot = f"131{when.year % 100:02d}{R('protc', ch).randint(1000000000, 9999999999)}"
    orig = f"131{dd(n['data_emissao']).year % 100:02d}{R('prot', ch).randint(1000000000, 9999999999)}"
    dh = f"{when.isoformat()}T10:14:52-03:00"
    return ("<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
            f"<procEventoNFe xmlns=\"http://www.portalfiscal.inf.br/nfe\" versao=\"1.00\"><evento versao=\"1.00\">"
            f"<infEvento Id=\"ID110111{ch}01\"><cOrgao>31</cOrgao><tpAmb>1</tpAmb><CNPJ>{digits(f['cnpj'])}</CNPJ>"
            f"<chNFe>{ch}</chNFe><dhEvento>{dh}</dhEvento><tpEvento>110111</tpEvento><nSeqEvento>1</nSeqEvento>"
            f"<verEvento>1.00</verEvento><detEvento versao=\"1.00\"><descEvento>Cancelamento</descEvento><nProt>{orig}</nProt>"
            f"<xJust>Erro no endereco de entrega e no destaque dos volumes, nota substituida</xJust></detEvento></infEvento>"
            f"</evento><retEvento versao=\"1.00\"><infEvento><tpAmb>1</tpAmb><verAplic>MG-NFE-4.0.12</verAplic><cOrgao>31</cOrgao>"
            f"<cStat>135</cStat><xMotivo>Evento registrado e vinculado a NF-e</xMotivo><chNFe>{ch}</chNFe><tpEvento>110111</tpEvento>"
            f"<xEvento>Cancelamento registrado</xEvento><nSeqEvento>1</nSeqEvento><dhRegEvento>{dh}</dhRegEvento>"
            f"<nProt>{nprot}</nProt></infEvento></retEvento></procEventoNFe>")


# ------------------------------------------------------------------ DANFE
def danfe(path, d, scanned=False):
    n, f, ob = d["n"], d["f"], d["ob"]
    h, mi, s = d["hora"]
    c = L.new(path, f"DANFE {n['numero']}", f["razao_social"], "DANFE")
    pages = [d["dets"][i:i + 22] for i in range(0, len(d["dets"]), 22)] or [[]]
    for pg, dets in enumerate(pages):
        y = L.H - 8 * mm
        # canhoto
        c.setDash(2, 2)
        c.line(L.LM, y - 15 * mm, L.RM, y - 15 * mm)
        c.setDash()
        c.rect(L.LM, y - 13 * mm, L.CW, 13 * mm)
        L.txt(c, L.LM + 1.5 * mm, y - 3.5 * mm, f"RECEBEMOS DE {D.safe(f['razao_social']).upper()} OS PRODUTOS CONSTANTES DA NOTA FISCAL INDICADA AO LADO", size=5.8)
        c.line(L.LM, y - 6 * mm, L.RM - 40 * mm, y - 6 * mm)
        c.line(L.LM + 40 * mm, y - 6 * mm, L.LM + 40 * mm, y - 13 * mm)
        L.txt(c, L.LM + 1.3, y - 8 * mm, "DATA DE RECEBIMENTO", size=5)
        L.txt(c, L.LM + 41 * mm, y - 8 * mm, "IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR", size=5)
        c.line(L.RM - 40 * mm, y, L.RM - 40 * mm, y - 13 * mm)
        L.txt(c, L.RM - 20 * mm, y - 5 * mm, "NF-e", size=10, bold=True, center=True)
        L.txt(c, L.RM - 20 * mm, y - 9 * mm, f"Nº {int(n['numero']):09,d}".replace(",", "."), size=7.5, bold=True, center=True)
        L.txt(c, L.RM - 20 * mm, y - 12 * mm, f"SÉRIE {int(n['serie']):03d}", size=7, center=True)
        y -= 18 * mm
        # header
        c.rect(L.LM, y - 32 * mm, 80 * mm, 32 * mm)
        L.txt(c, L.LM + 40 * mm, y - 9 * mm, D.safe(f["nome_fantasia"]).upper(), size=11, bold=True, center=True)
        L.wrap(c, L.LM + 3 * mm, y - 15 * mm, f"{f['razao_social']}\n{f['endereco']}\n{f['cidade']} - MG - CEP {f['cep']}\n{f['email']}",
               74 * mm, size=6.8)
        c.rect(L.LM + 80 * mm, y - 32 * mm, 30 * mm, 32 * mm)
        L.txt(c, L.LM + 95 * mm, y - 6 * mm, "DANFE", size=12, bold=True, center=True)
        L.txt(c, L.LM + 95 * mm, y - 9.5 * mm, "Documento Auxiliar da", size=5.8, center=True)
        L.txt(c, L.LM + 95 * mm, y - 12 * mm, "Nota Fiscal Eletrônica", size=5.8, center=True)
        L.txt(c, L.LM + 84 * mm, y - 17 * mm, "0 - ENTRADA", size=6)
        L.txt(c, L.LM + 84 * mm, y - 20 * mm, "1 - SAÍDA", size=6)
        c.rect(L.LM + 102 * mm, y - 21 * mm, 5 * mm, 5 * mm)
        L.txt(c, L.LM + 104.5 * mm, y - 19.8 * mm, "1", size=8, bold=True, center=True)
        L.txt(c, L.LM + 95 * mm, y - 25 * mm, f"Nº {int(n['numero']):09,d}".replace(",", "."), size=7.5, bold=True, center=True)
        L.txt(c, L.LM + 95 * mm, y - 28 * mm, f"SÉRIE {int(n['serie']):03d}  FOLHA {pg + 1}/{len(pages)}", size=6.3, center=True)
        x3 = L.LM + 110 * mm
        w3 = L.RM - x3
        c.rect(x3, y - 32 * mm, w3, 32 * mm)
        L.barcode(c, x3 + 3 * mm, y - 13 * mm, n["chave"], width=w3 - 6 * mm, height=10 * mm)
        c.line(x3, y - 15 * mm, L.RM, y - 15 * mm)
        L.txt(c, x3 + 1.3, y - 17.2 * mm, "CHAVE DE ACESSO", size=5)
        L.txt(c, x3 + w3 / 2, y - 21 * mm, L.chave_fmt(n["chave"]), size=7.6, bold=True, center=True)
        c.line(x3, y - 23 * mm, L.RM, y - 23 * mm)
        L.wrap(c, x3 + 2 * mm, y - 26 * mm, "Consulta de autenticidade no portal nacional da NF-e ou no site da Sefaz autorizadora", w3 - 4 * mm, size=6.2)
        y -= 32 * mm
        y = L.row(c, y, 7.5 * mm, [("Natureza da operação", NATOP, 0.55),
                                   ("Protocolo de autorização de uso", f"{d['nprot']} - {fd(d['emis'])} {h:02d}:{min(59, mi + 1):02d}:{s:02d}", 0.45)])
        y = L.row(c, y, 7.5 * mm, [("Inscrição estadual", f["ie"], 0.33), ("Inscrição estadual do subst. trib.", "", 0.33),
                                   ("CNPJ", f["cnpj"], 0.34)])
        y = L.band(c, y - 1 * mm, "DESTINATÁRIO / REMETENTE", h=3.6 * mm)
        y = L.row(c, y, 7.5 * mm, [("Nome / razão social", RAZAO.upper(), 0.55), ("CNPJ / CPF", CNPJ, 0.25),
                                   ("Data da emissão", fd(d["emis"]), 0.2)])
        y = L.row(c, y, 7.5 * mm, [("Endereço", EMP["endereco"], 0.45), ("Bairro / distrito", "Lourdes", 0.17), ("CEP", EMP["cep"], 0.13),
                                   ("Data da saída/entrada", fd(d["emis"]), 0.25)])
        y = L.row(c, y, 7.5 * mm, [("Município", "BELO HORIZONTE", 0.3), ("UF", "MG", 0.07), ("Fone/fax", EMP["telefone"], 0.2),
                                   ("Inscrição estadual", "ISENTO", 0.18), ("Hora da saída", f"{h:02d}:{mi:02d}:{s:02d}", 0.25)])
        y = L.band(c, y - 1 * mm, "LOCAL DE ENTREGA", h=3.6 * mm)
        y = L.row(c, y, 7.5 * mm, [("Nome / razão social", f"{RAZAO.upper()} - OBRA {D.safe(ob['nome']).upper()}", 0.6),
                                   ("Endereço", f"{ob['endereco']} - CEP {ob['cep']} - BELO HORIZONTE/MG", 0.4, {"size": 6.3})])
        y = L.band(c, y - 1 * mm, "FATURA / DUPLICATAS", h=3.6 * mm)
        dup_txt = "     ".join(f"{a}  venc. {fd(b)}  {brl(cv)}" for a, b, cv in d["dups"])
        y = L.row(c, y, 6.5 * mm, [("", dup_txt, 1.0)])
        y = L.band(c, y - 1 * mm, "CÁLCULO DO IMPOSTO", h=3.6 * mm)
        y = L.row(c, y, 7.5 * mm, [("Base de cálc. do ICMS", D.num(d["vprod"] + d["vfrete"] if d["crt3"] else 0), 0.16, {"right": True}),
                                   ("Valor do ICMS", D.num(d["vicms"]), 0.14, {"right": True}),
                                   ("Base cálc. ICMS S.T.", "0,00", 0.14, {"right": True}), ("Valor do ICMS subst.", "0,00", 0.14, {"right": True}),
                                   ("V. aprox. tributos", D.num(d["vicms"] + d["pis"] + d["cofins"]), 0.14, {"right": True}),
                                   ("Valor total dos produtos", D.num(d["vprod"]), 0.28, {"right": True})])
        y = L.row(c, y, 7.5 * mm, [("Valor do frete", D.num(d["vfrete"]), 0.14, {"right": True}), ("Valor do seguro", "0,00", 0.14, {"right": True}),
                                   ("Desconto", "0,00", 0.12, {"right": True}), ("Outras despesas", "0,00", 0.14, {"right": True}),
                                   ("Valor do IPI", "0,00", 0.12, {"right": True}),
                                   ("Valor total da nota", D.num(d["vnf"]), 0.34, {"right": True, "bold": True})])
        y = L.band(c, y - 1 * mm, "TRANSPORTADOR / VOLUMES TRANSPORTADOS", h=3.6 * mm)
        y = L.row(c, y, 7.5 * mm, [("Razão social", "O MESMO" if f["code"] in ("F01", "F02", "F04") else "", 0.4),
                                   ("Frete por conta", "0-Emitente (CIF)", 0.2), ("Placa do veículo",
                                   f"{R('placa', n['chave']).choice(['HMG', 'GTR', 'PUX', 'OPV', 'RFH'])}{R('placa2', n['chave']).randint(1, 9)}"
                                   f"{chr(65 + R('placa3', n['chave']).randint(0, 9))}{R('placa4', n['chave']).randint(10, 99)}", 0.2), ("UF", "MG", 0.2)])
        y = L.band(c, y - 1 * mm, "DADOS DOS PRODUTOS / SERVIÇOS", h=3.6 * mm)
        cols = [("CÓDIGO", 0.08), ("DESCRIÇÃO DO PRODUTO / SERVIÇO", 0.30), ("NCM/SH", 0.07), ("CST", 0.04), ("CFOP", 0.05),
                ("UN", 0.04), ("QUANT.", 0.08), ("V. UNIT.", 0.08), ("V. TOTAL", 0.09), ("BC ICMS", 0.08), ("V. ICMS", 0.06), ("ALÍQ.", 0.03)]
        x = L.LM
        c.setLineWidth(0.5)
        c.rect(L.LM, y - 4 * mm, L.CW, 4 * mm)
        for lab, fr in cols:
            L.txt(c, x + 0.8 * mm, y - 2.8 * mm, lab, size=4.8, bold=True)
            x += L.CW * fr
        y -= 4 * mm
        top = y
        for x_ in dets:
            i = x_["i"]
            vals = [i["insumo"], i["descricao"], i["ncm"], "000" if d["crt3"] else "0102", i["cfop"], i["unidade"].upper(),
                    D.num(Decimal(i["quantidade"]), 4), D.num(Decimal(i["preco_unitario"]), 4), D.num(x_["vprod"]),
                    D.num(x_["bc"]) if d["crt3"] else "0,00", D.num(x_["icms"]), "18" if d["crt3"] else "0"]
            x = L.LM
            for (lab, fr), v in zip(cols, vals):
                w = L.CW * fr
                if lab.startswith("DESCRI"):
                    L.wrap(c, x + 0.8 * mm, y - 2.8 * mm, v, w - 1.5 * mm, size=5.6, maxlines=2)
                else:
                    L.txt(c, x + w - 0.8 * mm if lab not in ("CÓDIGO", "NCM/SH", "CST", "CFOP", "UN") else x + 0.8 * mm,
                          y - 2.8 * mm, v, size=5.6, right=lab not in ("CÓDIGO", "NCM/SH", "CST", "CFOP", "UN"))
                x += w
            y -= 6.2 * mm
        bottom = 52 * mm
        c.rect(L.LM, bottom, L.CW, top - bottom)
        x = L.LM
        for lab, fr in cols[:-1]:
            x += L.CW * fr
            c.line(x, bottom, x, top + 4 * mm)
        y = bottom
        y = L.band(c, y - 1 * mm, "DADOS ADICIONAIS", h=3.6 * mm)
        c.rect(L.LM, 10 * mm, L.CW * 0.68, y - 10 * mm)
        c.rect(L.LM + L.CW * 0.68, 10 * mm, L.CW * 0.32, y - 10 * mm)
        L.txt(c, L.LM + 1.3, y - 2.5 * mm, "INFORMAÇÕES COMPLEMENTARES", size=5)
        L.txt(c, L.LM + L.CW * 0.68 + 1.3, y - 2.5 * mm, "RESERVADO AO FISCO", size=5)
        L.wrap(c, L.LM + 1.5 * mm, y - 5.5 * mm, infcpl(d), L.CW * 0.68 - 3 * mm, size=6, maxlines=12)
        L.footer(c)
        if scanned:
            _stamp(c, d)
        c.showPage()
    c.save()
    return path


def _stamp(c, d):
    """The storekeeper's 'RECEBIDO' stamp and signature on the paper copy that came with the truck."""
    from reportlab.lib import colors
    n = d["n"]
    pid = STOREKEEPER[n["obra_entrega"]]
    who = P(pid)["name"]
    r = R("stamp", n["chave"])
    c.saveState()
    c.translate(L.RM - 62 * mm, 70 * mm)
    c.rotate(r.uniform(-9, 7))
    c.setStrokeColor(colors.HexColor("#2E3F8F"))
    c.setFillColor(colors.HexColor("#2E3F8F"))
    c.setLineWidth(1.3)
    c.roundRect(0, 0, 56 * mm, 20 * mm, 3)
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(28 * mm, 14.5 * mm, "RECEBIDO")
    c.setFont("Helvetica", 7)
    ob = OBRAS[n["obra_entrega"]]
    c.setFont("Helvetica", 6.5)
    c.drawCentredString(28 * mm, 10 * mm, D.safe(f"SERRA DO IPÊ - ALMOX. OBRA {obra_short(n['obra_entrega']).upper()}"))
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(4 * mm, 3.5 * mm, D.safe(f"{fd(d['emis'])[:5]}  {who.split()[0]}"))
    c.restoreState()
    # handwritten check in the receipt stub
    c.saveState()
    c.setFillColor(colors.HexColor("#1F2F6B"))
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(L.LM + 4 * mm, L.H - 8 * mm - 12 * mm, fd(d["emis"]))
    c.drawString(L.LM + 46 * mm, L.H - 8 * mm - 12 * mm, D.safe(who))
    c.restoreState()


# ------------------------------------------------------------------ files
PDF_NAME = {"F01": "DANFE {n} CONCRETO ITATIAIA.pdf", "F02": "NFe_{n:09d}.pdf", "F03": "DANFE_{n}.pdf",
            "F04": "NF {n} - Ceramica Paraopeba.pdf", "F05": "Danfe-{chave}.pdf", "F06": "HIDRO MINAS NF {n}.pdf",
            "F07": "NFe {n} Serra Azul.pdf", "F08": "NF-e {n}.pdf", "F09": "danfe {n}.pdf", "F10": "DANFE {n:06d}.pdf",
            "F11": "nota {n} madeireira.pdf"}


def paths(n):
    emis = dd(n["data_emissao"])
    folder = FISCAL("Recebidas", "NF-e", f"{emis.year}-{emis.month:02d}")
    xp = os.path.join(folder, f"{n['chave']}-nfe.xml")
    if is_scan(n):
        r = R("scanname", n["chave"])
        pp = os.path.join(folder, f"scan_{emis.strftime('%Y%m%d')}_{r.randint(80000, 175959):06d}.pdf")
    else:
        pp = os.path.join(folder, PDF_NAME[n["fornecedor"]].format(n=int(n["numero"]), chave=n["chave"]))
    return xp, pp


def xml_bytes(n):
    return xml(data(n)).encode("utf-8")


def pdf_bytes(n):
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        danfe(p, data(n))
        return open(p, "rb").read()


def build(n):
    xp, pp = paths(n)
    d = data(n)
    D.write_bytes(xp, xml(d).encode("utf-8"))
    pdf = None
    if has_pdf(n):
        if is_scan(n):
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                clean = os.path.join(td, "c.pdf")
                danfe(clean, d, scanned=True)
                D.scan(clean, pp, ("nfe", n["chave"]), when=dd(n["data_emissao"]))
        else:
            danfe(pp, d)
        pdf = pp
    ev = None
    if n["status"] == "cancelada":
        import datetime as dt
        when = dd(n["data_emissao"]) + dt.timedelta(days=1)
        ev = os.path.join(os.path.dirname(xp), f"{n['chave']}-procEventoNFe-110111.xml")
        D.write_bytes(ev, cancel_event_xml(n, when).encode("utf-8"))
    return xp, pdf, ev


def run():
    docs = []
    lst = NFE
    if Out.sample:
        lst = [n for n in NFE if n["trap"] in ("obra_errada",)] + [n for n in NFE if n["fornecedor"] == "F01"][:1] + \
              [n for n in NFE if n["fornecedor"] == "F07" and not n["trap"]][:1]
    for n in lst:
        xp, pp, ev = build(n)
        docs.append({"chave": n["chave"], "numero": n["numero"], "fornecedor": n["fornecedor"], "xml": xp, "pdf": pp or "",
                     "evento": ev or "", "escaneado": bool(pp and is_scan(n))})
    return docs
