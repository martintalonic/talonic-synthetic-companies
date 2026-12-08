"""NFS-e (national standard, issued in Belo Horizonte): XML and DANFSe PDF.

Issued by Serra do Ipê for each approved measurement (Emitidas), and received from the subcontractors (Recebidas/NFS-e).
The XML follows the national layout (NFSe > infNFSe > DPS > infDPS) with the 50-digit access key; the DANFSe follows
the national auxiliary document's blocks. The QR code points to a fictional verification address."""
import os
from decimal import Decimal
from xml.sax.saxutils import escape

from reportlab.lib.units import mm

from . import layout as L
from .base import (D, Out, FISCAL, NFSE, NFSE_REC, MED_BY, OBRAS, CLI, FORN, EMP, CNPJ, CNPJ_N, RAZAO, IM, TEL, DOMAIN,
                   BANK_NAME, AG, CC, CLIENT_PEOPLE, R, dd, money, brl, fd, digits, MESES, ZERO, obra_short, ascii_up, P0, P1)

QR_URL = "https://nfse.consulta.example.invalid/danfse?chave="
BH = "3106200"
CTRIB = "070201"
XTRIB = ("Execução, por administração, empreitada ou subempreitada, de obras de construção civil, hidráulica ou elétrica "
         "e de outras obras semelhantes, inclusive sondagem, perfuração de poços, escavação, drenagem e irrigação, "
         "terraplanagem, pavimentação, concretagem e a instalação e montagem de produtos, peças e equipamentos")
NBS = "114031000"


def cno(oid):
    r = R("cno", oid)
    return f"90.{r.randint(100, 999)}.{r.randint(10000, 99999)}/{r.randint(70, 79)}"


def _v(x):
    return f"{Decimal(x):.2f}"


def _addr_split(s):
    """'Rua X, 123, sala 4, Bairro' -> (logradouro, numero, complemento, bairro)."""
    p = [x.strip() for x in s.split(",")]
    lgr, nro = p[0], p[1] if len(p) > 1 else "S/N"
    bairro = p[-1] if len(p) > 2 else ""
    comp = ", ".join(p[2:-1]) if len(p) > 3 else ""
    return lgr, nro, comp, bairro


def dh(d, h, mi, s):
    return f"{d.isoformat()}T{h:02d}:{mi:02d}:{s:02d}-03:00"


# ------------------------------------------------------------------ data for one NFS-e
def issued(n):
    """Serra do Ipê -> client, from nfse_emitidas.csv."""
    o = OBRAS[n["obra"]]
    c = CLI[n["cliente"]]
    m = MED_BY[n["bm"]]
    emis = dd(n["data_emissao"])
    r = R("nfsehora", n["numero"])
    h, mi, s = r.randint(9, 17), r.randint(0, 59), r.randint(0, 59)
    reaj = money(m["reajuste"])
    num_bm = int(m["numero"])
    tipo = "empreitada global com fornecimento de materiais" if "global" in o["tipo_empreitada"] else \
        "empreitada parcial (estrutura, vedações, revestimentos e acabamentos), com fornecimento de materiais"
    desc = (f"Execução de obra de construção civil por {tipo} - {o['nome']}, {o['endereco']}, Belo Horizonte/MG, "
            f"CEP {o['cep']}. Medição nº {num_bm:02d} referente ao período de {fd(dd(m['periodo_ini']))} a "
            f"{fd(dd(m['periodo_fim']))}, conforme Boletim de Medição nº {num_bm:02d} aprovado pela fiscalização em "
            f"{fd(dd(m['data_aprovacao']))}. Contrato {o['contrato']}. CNO {cno(o['id'])}.")
    inf = []
    if reaj:
        inf.append(f"Valor inclui reajuste contratual pelo INCC-DI de {brl(reaj)} (fator {D.num(Decimal(m['fator_aplicado']), 6)}).")
    inf.append(f"Dedução de materiais aplicados na obra ({D.num(Decimal(o['materiais_pct']) * 100, 0)}% conforme contrato): "
               f"{brl(n['deducao_materiais'])}. Base de cálculo do ISSQN: {brl(n['base_iss'])}.")
    if n["iss_retido"] == "true":
        inf.append("ISSQN retido pelo tomador, substituto tributário (Lei Municipal de Belo Horizonte).")
    if money(n["inss_retido"]):
        inf.append(f"Retenção de 11% para a Previdência Social (Lei 8.212/91, art. 31) sobre {brl(n['base_inss'])}: "
                   f"{brl(n['inss_retido'])}.")
    if money(n["caucao"]):
        inf.append(f"Retenção contratual (caução) de 5% sobre o valor bruto: {brl(n['caucao'])}.")
    inf.append(f"Valor líquido a pagar: {brl(n['valor_liquido'])}. Vencimento: {fd(dd(n['vencimento']))}.")
    inf.append(f"Pagamento: {BANK_NAME} (739), agência {AG}, conta corrente {CC}. Chave PIX: CNPJ {CNPJ}.")
    inf.append("Valores de CBS e IBS informados apenas para fins de teste (LC 214/2025, ano de 2026).")
    lgr, nro, comp, bairro = _addr_split(c["endereco"])
    elgr, enro, ecomp, ebairro = _addr_split(EMP["endereco"])
    return {
        "numero": int(n["numero"]), "chave": n["chave"], "emis": emis, "hora": (h, mi, s), "competencia": dd(n["competencia"] + "-01"),
        "ndps": int(n["numero"]) - 1000, "serie": "900",
        "prest": {"cnpj": CNPJ, "im": IM, "nome": RAZAO, "lgr": elgr, "nro": enro, "comp": ecomp, "bairro": ebairro,
                  "cep": EMP["cep"], "mun": "Belo Horizonte", "fone": TEL, "email": f"financeiro@{DOMAIN}",
                  "simples": False},
        "toma": {"cnpj": c["cnpj"], "im": c["inscricao_municipal"], "nome": c["razao_social"], "lgr": lgr, "nro": nro,
                 "comp": comp, "bairro": bairro, "cep": c["cep"], "mun": "Belo Horizonte",
                 "email": CLIENT_PEOPLE[c["code"]][-1]["email"]},
        "desc": desc, "inf": " ".join(inf), "obra": o, "cno": cno(o["id"]),
        "vserv": money(n["valor_servicos"]), "vded": money(n["deducao_materiais"]), "vbc": money(n["base_iss"]),
        "aliq": Decimal("3.00"), "viss": money(n["iss"]), "iss_ret": n["iss_retido"] == "true",
        "vinss": money(n["inss_retido"]), "vliq_nfse": money(n["valor_servicos"]) - (money(n["iss"]) if n["iss_retido"] == "true" else ZERO) - money(n["inss_retido"]),
        "cbs": money(n["cbs_info"]), "ibs": money(n["ibs_info"]),
    }


def received(s):
    """Subcontractor -> Serra do Ipê, from nfse_recebidas.csv."""
    f = FORN[s["fornecedor"]]
    o = OBRAS[s["obra"]]
    emis = dd(s["data_emissao"])
    r = R("nfserec", s["chave"])
    h, mi, sec = r.randint(8, 18), r.randint(0, 59), r.randint(0, 59)
    y, m = int(s["competencia"][:4]), int(s["competencia"][5:])
    servico = {"F12": "Execução de forros, shafts e paredes em drywall e gesso acartonado",
               "F13": "Execução de instalações elétricas e de lógica (mão de obra e materiais de consumo)",
               "F14": "Execução de instalações hidrossanitárias (mão de obra)",
               "F15": "Serviços de pintura (preparação, massa e acabamento)",
               "F16": "Serviços de impermeabilização",
               "F19": "Empreitada de mão de obra para armação, fôrmas, alvenaria, reboco e contrapiso"}[f["code"]]
    desc = (f"{servico} na obra {o['nome']} ({o['endereco']}, Belo Horizonte/MG), conforme medição de "
            f"{MESES[m - 1]}/{y} e contrato de subempreitada com Construtora Serra do Ipê Ltda.")
    inf = []
    if money(s["inss_retido"]):
        inf.append(f"Retenção de 11% ao INSS sobre a mão de obra ({brl(s['base_inss'])}): {brl(s['inss_retido'])}.")
    inf.append("ISSQN retido pelo tomador.")
    inf.append(f"Valor líquido: {brl(s['valor_liquido'])}. Dados para depósito: chave PIX {f['cnpj']}.")
    lgr, nro, comp, bairro = _addr_split(f["endereco"])
    elgr, enro, ecomp, ebairro = _addr_split(EMP["endereco"])
    mun = f["cidade"]
    vserv = money(s["valor_servicos"])
    viss = money(s["iss_retido"])
    return {
        "numero": int(s["numero"]), "chave": s["chave"], "emis": emis, "hora": (h, mi, sec), "competencia": dd(s["competencia"] + "-01"),
        "ndps": int(s["numero"]), "serie": "1",
        "prest": {"cnpj": f["cnpj"], "im": f["im"], "nome": f["razao_social"], "lgr": lgr, "nro": nro, "comp": comp,
                  "bairro": bairro, "cep": f["cep"], "mun": mun, "fone": "", "email": f["email"], "simples": f["crt"] == "1"},
        "toma": {"cnpj": CNPJ, "im": IM, "nome": RAZAO, "lgr": elgr, "nro": enro, "comp": ecomp, "bairro": ebairro,
                 "cep": EMP["cep"], "mun": "Belo Horizonte", "email": f"financeiro@{DOMAIN}"},
        "desc": desc, "inf": " ".join(inf), "obra": o, "cno": cno(o["id"]),
        "vserv": vserv, "vded": ZERO, "vbc": vserv, "aliq": Decimal("3.00"), "viss": viss, "iss_ret": True,
        "vinss": money(s["inss_retido"]), "vliq_nfse": vserv - viss - money(s["inss_retido"]),
        "cbs": ZERO if f["crt"] == "1" else (vserv * Decimal("0.009")).quantize(Decimal("0.01")),
        "ibs": ZERO if f["crt"] == "1" else (vserv * Decimal("0.001")).quantize(Decimal("0.01")),
    }


# ------------------------------------------------------------------ XML
def xml(d):
    e = lambda s: escape(str(s))  # noqa: E731
    p, t = d["prest"], d["toma"]
    h, mi, s = d["hora"]
    proc = dh(d["emis"], h, mi + 1 if mi < 59 else mi, s)
    dps_id = f"DPS{BH}2{digits(p['cnpj'])}{int(d['serie']):05d}{d['ndps']:015d}"
    ret_iss = "2" if d["iss_ret"] else "1"
    simp = "3" if p["simples"] else "1"
    cp = f"<vRetCP>{_v(d['vinss'])}</vRetCP>" if d["vinss"] else ""
    ded = f"<vDedRed><vDR>{_v(d['vded'])}</vDR></vDedRed>" if d["vded"] else ""
    obra = d["obra"]
    olgr, onro, ocomp, obairro = _addr_split(obra["endereco"])
    ibscbs = ""
    if d["cbs"]:
        ibscbs = (f"<IBSCBS><finNFSe>0</finNFSe><indFinal>0</indFinal><cIndOp>100301</cIndOp><valores><trib><gIBSCBS>"
                  f"<CST>000</CST><cClassTrib>000001</cClassTrib></gIBSCBS></trib></valores>"
                  f"<totCIBS><vTotNF>{_v(d['vserv'])}</vTotNF><gIBS><vIBSTot>{_v(d['ibs'])}</vIBSTot></gIBS>"
                  f"<gCBS><vCBS>{_v(d['cbs'])}</vCBS></gCBS></totCIBS></IBSCBS>")
    vret = (d["viss"] if d["iss_ret"] else ZERO) + d["vinss"]
    out = f"""<?xml version="1.0" encoding="UTF-8"?>
<NFSe xmlns="http://www.sped.fazenda.gov.br/nfse" versao="1.00">
  <infNFSe Id="NFS{d['chave']}">
    <xLocEmi>{e(p['mun'])}</xLocEmi>
    <xLocPrestacao>Belo Horizonte</xLocPrestacao>
    <nNFSe>{d['numero']}</nNFSe>
    <cLocIncid>{BH}</cLocIncid>
    <xLocIncid>Belo Horizonte</xLocIncid>
    <xTribNac>{e(XTRIB)}</xTribNac>
    <verAplic>SefinNac_Pre_1.4.0</verAplic>
    <ambGer>2</ambGer>
    <tpEmis>1</tpEmis>
    <procEmi>2</procEmi>
    <cStat>100</cStat>
    <dhProc>{proc}</dhProc>
    <nDFSe>{d['numero'] + 3100000}</nDFSe>
    <emit>
      <CNPJ>{digits(p['cnpj'])}</CNPJ>
      <IM>{digits(p['im'])}</IM>
      <xNome>{e(p['nome'])}</xNome>
      <enderNac>
        <xLgr>{e(p['lgr'])}</xLgr>
        <nro>{e(p['nro'])}</nro>{f'''
        <xCpl>{e(p['comp'])}</xCpl>''' if p['comp'] else ''}
        <xBairro>{e(p['bairro'])}</xBairro>
        <cMun>{BH if p['mun'] == 'Belo Horizonte' else '3118601' if p['mun'] == 'Contagem' else '3154606' if p['mun'] == 'Ribeirão das Neves' else BH}</cMun>
        <UF>MG</UF>
        <CEP>{digits(p['cep'])}</CEP>
      </enderNac>{f'''
      <fone>{digits(p['fone'])}</fone>''' if p['fone'] else ''}
      <email>{e(p['email'])}</email>
    </emit>
    <valores>
      <vCalcDR>{_v(d['vded'])}</vCalcDR>
      <vBC>{_v(d['vbc'])}</vBC>
      <pAliqAplic>{_v(d['aliq'])}</pAliqAplic>
      <vISSQN>{_v(d['viss'])}</vISSQN>
      <vTotalRet>{_v(vret)}</vTotalRet>
      <vLiq>{_v(d['vliq_nfse'])}</vLiq>
    </valores>
    <DPS versao="1.00">
      <infDPS Id="{dps_id}">
        <tpAmb>1</tpAmb>
        <dhEmi>{dh(d['emis'], h, mi, s)}</dhEmi>
        <verAplic>EmissorWeb_1.4.0</verAplic>
        <serie>{d['serie']}</serie>
        <nDPS>{d['ndps']}</nDPS>
        <dCompet>{d['competencia'].isoformat()}</dCompet>
        <tpEmit>1</tpEmit>
        <cLocEmi>{BH}</cLocEmi>
        <prest>
          <CNPJ>{digits(p['cnpj'])}</CNPJ>
          <IM>{digits(p['im'])}</IM>{f'''
          <fone>{digits(p['fone'])}</fone>''' if p['fone'] else ''}
          <email>{e(p['email'])}</email>
          <regTrib>
            <opSimpNac>{simp}</opSimpNac>
            <regEspTrib>0</regEspTrib>
          </regTrib>
        </prest>
        <toma>
          <CNPJ>{digits(t['cnpj'])}</CNPJ>
          <IM>{digits(t['im'])}</IM>
          <xNome>{e(t['nome'])}</xNome>
          <end>
            <endNac>
              <cMun>{BH}</cMun>
              <CEP>{digits(t['cep'])}</CEP>
            </endNac>
            <xLgr>{e(t['lgr'])}</xLgr>
            <nro>{e(t['nro'])}</nro>{f'''
            <xCpl>{e(t['comp'])}</xCpl>''' if t['comp'] else ''}
            <xBairro>{e(t['bairro'])}</xBairro>
          </end>
          <email>{e(t['email'])}</email>
        </toma>
        <serv>
          <locPrest>
            <cLocPrestacao>{BH}</cLocPrestacao>
          </locPrest>
          <cServ>
            <cTribNac>{CTRIB}</cTribNac>
            <cTribMun>001</cTribMun>
            <xDescServ>{e(d['desc'])}</xDescServ>
            <cNBS>{NBS}</cNBS>
          </cServ>
          <obra>
            <cObra>{digits(d['cno'])}</cObra>
            <end>
              <CEP>{digits(obra['cep'])}</CEP>
              <xLgr>{e(olgr)}</xLgr>
              <nro>{e(onro)}</nro>
              <xBairro>{e(obairro)}</xBairro>
            </end>
          </obra>
        </serv>
        <valores>
          <vServPrest>
            <vServ>{_v(d['vserv'])}</vServ>
          </vServPrest>{ded}
          <trib>
            <tribMun>
              <tribISSQN>1</tribISSQN>
              <tpRetISSQN>{ret_iss}</tpRetISSQN>
              <pAliq>{_v(d['aliq'])}</pAliq>
            </tribMun>
            <tribFed>{cp}
            </tribFed>
            <totTrib>
              <indTotTrib>0</indTotTrib>
            </totTrib>
          </trib>
        </valores>{ibscbs}
        <infCompl>
          <xInfComp>{e(d['inf'])}</xInfComp>
        </infCompl>
      </infDPS>
    </DPS>
  </infNFSe>
</NFSe>
"""
    return "\n".join(x for x in out.split("\n") if x.strip() != "")


# ------------------------------------------------------------------ DANFSe
def danfse(path, d):
    p, t = d["prest"], d["toma"]
    h, mi, s = d["hora"]
    c = L.new(path, f"DANFSe {d['numero']}", p["nome"], "Emissor Nacional NFS-e")
    y = L.H - 10 * mm
    # header
    c.setLineWidth(0.8)
    c.rect(L.LM, y - 24 * mm, L.CW, 24 * mm)
    L.txt(c, L.LM + 3 * mm, y - 7 * mm, "DANFSe v1.0", size=13, bold=True)
    L.txt(c, L.LM + 3 * mm, y - 11.5 * mm, "Documento Auxiliar da NFS-e", size=8)
    L.txt(c, L.LM + 3 * mm, y - 16 * mm, "NFS-e - Nota Fiscal de Serviço eletrônica", size=7)
    L.txt(c, L.LM + 3 * mm, y - 20 * mm, f"Município de emissão: {p['mun']} - MG", size=7)
    L.txt(c, L.LM + 85 * mm, y - 7 * mm, "Chave de Acesso da NFS-e", size=6.5, bold=True)
    L.txt(c, L.LM + 85 * mm, y - 11 * mm, L.chave_fmt(d["chave"], 5), size=6.8, font="Courier-Bold")
    L.txt(c, L.LM + 85 * mm, y - 16 * mm, f"Número da NFS-e: {d['numero']}", size=8, bold=True)
    L.txt(c, L.LM + 85 * mm, y - 20 * mm, f"Competência: {fd(d['competencia'])}   Emissão: {fd(d['emis'])} {h:02d}:{mi:02d}:{s:02d}", size=7)
    L.qr(c, L.RM - 24 * mm, y - 23 * mm, QR_URL + d["chave"], 22 * mm)
    y -= 24 * mm
    y = L.row(c, y, 8 * mm, [("Número da DPS", str(d["ndps"]), 0.2), ("Série da DPS", d["serie"], 0.15),
                             ("Data e hora da emissão da DPS", f"{fd(d['emis'])} {h:02d}:{mi:02d}:{s:02d}", 0.3),
                             ("Situação", "NFS-e autorizada", 0.35)])
    y = L.band(c, y - 1.5 * mm, "EMITENTE DA NFS-e  /  PRESTADOR DO SERVIÇO")
    y = L.row(c, y, 8 * mm, [("CNPJ / CPF", p["cnpj"], 0.25), ("Inscrição municipal", p["im"], 0.2),
                             ("Telefone", p["fone"] or "-", 0.2), ("E-mail", p["email"], 0.35)])
    y = L.row(c, y, 8 * mm, [("Nome / Nome empresarial", p["nome"], 0.6),
                             ("Simples Nacional", "Optante - ME/EPP" if p["simples"] else "Não optante", 0.4)])
    y = L.row(c, y, 8 * mm, [("Endereço", f"{p['lgr']}, {p['nro']}{', ' + p['comp'] if p['comp'] else ''} - {p['bairro']}", 0.6),
                             ("Município", f"{p['mun']} - MG", 0.25), ("CEP", p["cep"], 0.15)])
    y = L.band(c, y - 1.5 * mm, "TOMADOR DO SERVIÇO")
    y = L.row(c, y, 8 * mm, [("CNPJ / CPF", t["cnpj"], 0.25), ("Inscrição municipal", t["im"], 0.2),
                             ("E-mail", t["email"], 0.55)])
    y = L.row(c, y, 8 * mm, [("Nome / Nome empresarial", t["nome"], 1.0)])
    y = L.row(c, y, 8 * mm, [("Endereço", f"{t['lgr']}, {t['nro']}{', ' + t['comp'] if t['comp'] else ''} - {t['bairro']}", 0.6),
                             ("Município", "Belo Horizonte - MG", 0.25), ("CEP", t["cep"], 0.15)])
    y = L.band(c, y - 1.5 * mm, "INTERMEDIÁRIO DO SERVIÇO")
    y = L.row(c, y, 6 * mm, [("", "NÃO IDENTIFICADO NA NFS-e", 1.0, {"center": True})])
    y = L.band(c, y - 1.5 * mm, "SERVIÇO PRESTADO")
    y = L.row(c, y, 8 * mm, [("Código de tributação nacional", "07.02.01", 0.25), ("Código de tributação municipal", "001", 0.25),
                             ("Local da prestação", "Belo Horizonte - MG", 0.25), ("País da prestação", "Brasil", 0.25)])
    y = L.row(c, y, 8 * mm, [("Cadastro Nacional de Obras (CNO)", d["cno"], 0.35),
                             ("Endereço da obra", f"{d['obra']['endereco']} - CEP {d['obra']['cep']}", 0.65)])
    c.rect(L.LM, y - 30 * mm, L.CW, 30 * mm)
    L.txt(c, L.LM + 1.3, y - 6.3, "DESCRIÇÃO DO SERVIÇO", size=5.2)
    L.wrap(c, L.LM + 1.6 * mm, y - 5 * mm, d["desc"], L.CW - 4 * mm, size=7.2)
    y -= 30 * mm
    y = L.band(c, y - 1.5 * mm, "TRIBUTAÇÃO MUNICIPAL")
    y = L.row(c, y, 8 * mm, [("Tributação do ISSQN", "Operação tributável", 0.25), ("Município de incidência", "Belo Horizonte - MG", 0.25),
                             ("Regime especial de tributação", "Nenhum", 0.25),
                             ("Retenção do ISSQN", "Retido pelo tomador" if d["iss_ret"] else "Não retido", 0.25)])
    y = L.row(c, y, 8 * mm, [("Valor do serviço", brl(d["vserv"]), 0.2, {"right": True}),
                             ("Deduções / reduções", brl(d["vded"]), 0.2, {"right": True}),
                             ("Base de cálculo", brl(d["vbc"]), 0.2, {"right": True}),
                             ("Alíquota aplicada", f"{D.num(d['aliq'])}%", 0.2, {"right": True}),
                             ("ISSQN apurado", brl(d["viss"]), 0.2, {"right": True})])
    y = L.band(c, y - 1.5 * mm, "TRIBUTAÇÃO FEDERAL")
    y = L.row(c, y, 8 * mm, [("IRRF", "-", 0.2, {"right": True}), ("Contribuição previdenciária - retida", brl(d["vinss"]) if d["vinss"] else "-", 0.2, {"right": True}),
                             ("CSLL", "-", 0.2, {"right": True}), ("PIS", "-", 0.2, {"right": True}), ("COFINS", "-", 0.2, {"right": True})])
    if d["cbs"]:
        y = L.row(c, y, 8 * mm, [("CBS (informativo 2026)", brl(d["cbs"]), 0.25, {"right": True}),
                                 ("IBS (informativo 2026)", brl(d["ibs"]), 0.25, {"right": True}),
                                 ("Situação", "Sem recolhimento (fase de teste)", 0.5)])
    y = L.band(c, y - 1.5 * mm, "VALOR TOTAL DA NFS-e")
    vret_iss = d["viss"] if d["iss_ret"] else ZERO
    y = L.row(c, y, 8 * mm, [("Valor do serviço", brl(d["vserv"]), 0.2, {"right": True}),
                             ("Desconto condicionado", "R$ 0,00", 0.15, {"right": True}),
                             ("Desconto incondicionado", "R$ 0,00", 0.15, {"right": True}),
                             ("ISSQN retido", brl(vret_iss), 0.15, {"right": True}),
                             ("Retenções federais", brl(d["vinss"]), 0.15, {"right": True}),
                             ("Valor líquido da NFS-e", brl(d["vliq_nfse"]), 0.2, {"right": True, "bold": True})])
    y = L.band(c, y - 1.5 * mm, "INFORMAÇÕES COMPLEMENTARES")
    hbox = max(22 * mm, y - 14 * mm - 0)
    hbox = 34 * mm
    c.rect(L.LM, y - hbox, L.CW, hbox)
    L.wrap(c, L.LM + 1.6 * mm, y - 3.5 * mm, d["inf"], L.CW - 4 * mm, size=6.8)
    L.txt(c, L.LM, 8 * mm, f"A autenticidade desta NFS-e pode ser verificada pela leitura do QR Code ou pela consulta da chave de acesso.", size=5.8)
    L.footer(c)
    c.showPage()
    c.save()
    return path


# ------------------------------------------------------------------ files
def issued_paths(n):
    emis = dd(n["data_emissao"])
    folder = FISCAL("Emitidas", f"{emis.year}-{emis.month:02d}")
    cl = {"C1": "Lagoa Serena", "C2": "Mantiqueira", "C3": "Vita Mater", "C4": "Alto Buritis"}[n["cliente"]]
    bm = int(n["bm"].split("-")[-1])
    return (os.path.join(folder, f"{n['chave']}-nfse.xml"),
            os.path.join(folder, f"DANFSe {n['numero']} - {cl} - BM{bm:02d}.pdf"))


SUB_PDF = {"F12": "NFSe_{n}_BeloValeDrywall.pdf", "F13": "JR INSTALACOES NFS {n}.pdf", "F14": "Hidrotec - NFS-e {n}.pdf",
           "F15": "nota {n} pinturas ouro preto.pdf", "F16": "NF {n} Sol Nascente.pdf", "F19": "CONSTRUMAO NFSE {n:05d}.pdf"}


def received_paths(s):
    emis = dd(s["data_emissao"])
    folder = FISCAL("Recebidas", "NFS-e", f"{emis.year}-{emis.month:02d}")
    return (os.path.join(folder, f"{s['chave']}-nfse.xml"),
            os.path.join(folder, SUB_PDF[s["fornecedor"]].format(n=int(s["numero"]))))


def issued_bytes(n):
    d = issued(n)
    return xml(d).encode("utf-8"), d


def build_issued(n, xml_path=None, pdf_path=None):
    xp, pp = issued_paths(n)
    xb, d = issued_bytes(n)
    D.write_bytes(xml_path or xp, xb)
    danfse(pdf_path or pp, d)
    return xml_path or xp, pdf_path or pp


def build_received(s):
    xp, pp = received_paths(s)
    d = received(s)
    D.write_bytes(xp, xml(d).encode("utf-8"))
    danfse(pp, d)
    return xp, pp


def run():
    docs = []
    issued_ = [n for n in NFSE if n["no_periodo"] == "true"]
    recs = NFSE_REC
    if Out.sample:
        issued_ = [n for n in issued_ if n["bm"] == "BM-202-13"]
        recs = [s for s in recs if s["fornecedor"] == "F19"][:1]
    for n in issued_:
        xp, pp = build_issued(n)
        docs.append({"tipo": "nfse_emitida", "numero": n["numero"], "chave": n["chave"], "xml": xp, "pdf": pp, "bm": n["bm"]})
    for s in recs:
        xp, pp = build_received(s)
        docs.append({"tipo": "nfse_recebida", "numero": s["numero"], "chave": s["chave"], "xml": xp, "pdf": pp, "bm": ""})
    return docs
