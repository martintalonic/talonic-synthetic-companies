"""Sienge (construction ERP): the Excel reports as Sienge exports them (title block, filters, Sienge column names)."""
import datetime as dt
from decimal import Decimal

from .base import (D, Out, SIENGE, OBRAS, CLI, FORN, FORN_BY_CREDOR, NFSE, RECEB, CP, PEDIDOS, PCI, NFE, NFEI,
                   NFSE_REC, BUDGET, BANK, IMPOSTOS, P0, P1, TODAY, RAZAO, CNPJ, dd, money, ZERO, fd, P)

EMIT = dt.datetime(2026, 12, 7, 8, 42)
OBRA_NOME = {oid: f"{o['sienge_obra']} - {D.safe(o['nome']).upper()}" for oid, o in OBRAS.items()}
OBRA_NOME["ADM"] = "1 - ADMINISTRACAO CENTRAL"


def head(title, filtros, user):
    return [["Sienge Plataforma"], [f"{RAZAO.upper()} - CNPJ {CNPJ}"], [title], [filtros],
            [f"Emitido em {EMIT.strftime('%d/%m/%Y %H:%M')} por {user}"], []]


def sheet(name, title, filtros, user, header, data, money_cols=(), date_cols=(), widths=None):
    rows = head(title, filtros, user) + [header] + data
    hdr = 6
    fmts = {c: "#,##0.00" for c in money_cols}
    fmts.update({c: "DD/MM/YYYY" for c in date_cols})
    return {"name": name, "rows": rows, "bold_rows": [0, 2, hdr], "formats": fmts, "freeze": f"A{hdr + 2}",
            "autofilter": True, "header_fill": "DCE6F1", "widths": widths or {}}


def _d(s):
    return dd(s) if s else None


# ------------------------------------------------------------------ receivables
def receber():
    data = []
    tit = 5310
    by_num = {}
    for n in sorted(NFSE, key=lambda x: int(x["numero"])):
        emis = dd(n["data_emissao"])
        if n["no_periodo"] != "true" and not (n["data_recebimento"] and dd(n["data_recebimento"]) >= P0) and n["saldo"] in ("0", "0.00"):
            continue
        tit += 1
        c = CLI[n["cliente"]]
        rec = money(n["recebido"])
        bruto = money(n["valor_servicos"])
        iss = money(n["iss"]) if n["iss_retido"] == "true" else ZERO
        liq = money(n["valor_liquido"])
        saldo = liq - rec if rec < liq else ZERO
        sit = "Recebido" if saldo == 0 else ("Parcialmente recebido" if rec else ("Vencido" if dd(n["vencimento"]) < P1 else "A vencer"))
        # Sienge was set up expecting the ISS withheld on every invoice of the site:
        if n["erro"].startswith("NFS-e emitida sem a retenção"):
            iss = money(n["iss"])
            liq = bruto - iss - money(n["inss_retido"]) - money(n["caucao"])
            saldo = ZERO
            sit = "Recebido"
        data.append([1, OBRA_NOME[n["obra"]], int(c["sienge_codigo"]), c["sienge_nome"], "NFSE", int(n["numero"]), tit, "1/1",
                     emis, dd(n["vencimento"]), bruto, iss, money(n["inss_retido"]), money(n["caucao"]), liq,
                     _d(n["data_recebimento"]), rec if rec else None, saldo, sit, f"Medição {n['bm'].split('-')[-1]} - {n['competencia'][5:]}/{n['competencia'][:4]}"])
        by_num[n["numero"]] = tit
    # Buritis caução: one receivable title for the accumulated retention, partly received
    tot = money(next(r for r in RECEB if r["tipo"] == "devolução de caução")["valor"])
    from .base import RES
    total = money(RES["caucao_buritis"]["total"])
    c = CLI["C4"]
    tit += 1
    data.append([1, OBRA_NOME["OB-198"], int(c["sienge_codigo"]), c["sienge_nome"], "CAU", 7, tit, "1/1", dd("2026-07-31"),
                 dd("2026-10-15"), total, ZERO, ZERO, ZERO, total, dd("2026-10-20"), tot, total - tot,
                 "Parcialmente recebido", "Devolução de caução contratual (5%)"])
    data.sort(key=lambda r: (r[8], r[5]))
    hdr = ["Empresa", "Obra", "Cód. cliente", "Cliente", "Tipo doc.", "Nº documento", "Título", "Parcela", "Data emissão",
           "Data vencimento", "Valor bruto", "ISS retido", "INSS retido", "Caução retida", "Valor líquido", "Data recebimento",
           "Valor recebido", "Saldo", "Situação", "Observação"]
    sh = sheet("Títulos a receber", "Relatório de Títulos a Receber - Analítico",
               f"Filtros: Empresa 1 | Emissão de {fd(dd('2026-05-01'))} a {fd(P1)} | Todas as obras | Situação: todas",
               "juliana.rocha", hdr, data, money_cols=(10, 11, 12, 13, 14, 16, 17), date_cols=(8, 9, 15))
    path = SIENGE("Contas a receber - Títulos a receber 06-2026 a 11-2026.xlsx")
    D.xlsx(path, [sh], creator="Sienge", when=EMIT)
    return path, len(data)


# ------------------------------------------------------------------ payables
def pagar():
    data = []
    for c in CP:
        f = FORN_BY_CREDOR.get(c["credor"])
        sit = "Pago" if c["data_pagamento"] else ("Vencido" if dd(c["data_vencimento"]) < P1 else "A pagar")
        data.append([int(c["credor"]), D.safe(f["razao_social"]).upper() if f else c["credor_nome"], c["tipo_documento"],
                     c["documento"], int(c["titulo"]), c["parcela"], dd(c["data_emissao"]), dd(c["data_vencimento"]),
                     money(c["valor_bruto"]), money(c["retencoes"]), money(c["valor_liquido"]), _d(c["data_pagamento"]),
                     money(c["valor_pago"]) if c["data_pagamento"] else None, f"{D.safe('Inconfidência')} 0412-7 / 18233-5" if c["data_pagamento"] else "",
                     OBRA_NOME.get(c["obra"], c["obra"]), int(c["centro_custo"]) if c["centro_custo"] else None,
                     c["plano_financeiro"], sit])
    # payroll, taxes, utilities and benefits: booked in Sienge from the bank and the tax calendar
    tit = 30500
    cred = {"folha": (900, "FOLHA DE PAGAMENTO", "3.02.01 Salários e ordenados"),
            "concessionária": (None, None, "3.01.04 Energia e água das obras"),
            "benefício": (None, None, "3.02.03 Benefícios (VT e cesta básica)"),
            "tributo": (950, "RECEITA FEDERAL / PBH / FGTS", "4.01.01 Tributos e encargos")}
    for b in BANK:
        if b["tipo"] not in cred or not b["valor"].startswith("-"):
            continue
        tit += 1
        code, nome, plano = cred[b["tipo"]]
        hist = b["historico"]
        if b["tipo"] == "concessionária":
            code, nome = (960, "CEMIG DISTRIBUICAO") if "CEMIG" in hist else (961, "COPASA MG")
        if b["tipo"] == "benefício":
            code, nome = (970, "BHTRANS VALE TRANSPORTE") if "VALE" in hist else (971, "MINAS ALIMENTOS CESTAS")
        d = dd(b["data"])
        v = -money(b["valor"])
        data.append([code, nome, "GUIA" if b["tipo"] == "tributo" else ("FOLHA" if b["tipo"] == "folha" else "FAT"),
                     b["ref"] or hist, tit, "1/1", d, d, v, ZERO, v, d, v, "Inconfidencia 0412-7 / 18233-5",
                     OBRA_NOME["ADM"], 1, plano, "Pago"])
    data.sort(key=lambda r: (r[7], r[4]))
    hdr = ["Cód. credor", "Credor", "Tipo doc.", "Nº documento", "Título", "Parcela", "Data emissão", "Data vencimento",
           "Valor bruto", "Impostos retidos", "Valor líquido", "Data pagamento", "Valor pago", "Conta corrente",
           "Obra", "Centro de custo", "Plano financeiro", "Situação"]
    sh = sheet("Títulos a pagar", "Relatório de Títulos a Pagar - Analítico (com baixas)",
               f"Filtros: Empresa 1 | Vencimento de {fd(P0)} a {fd(dd('2027-02-28'))} | Todas as obras | Situação: todas",
               "juliana.rocha", hdr, data, money_cols=(8, 9, 10, 12), date_cols=(6, 7, 11))
    path = SIENGE("Contas a pagar - Títulos a pagar e baixas 06-2026 a 11-2026.xlsx")
    D.xlsx(path, [sh], creator="Sienge", when=EMIT)
    return path, len(data)


# ------------------------------------------------------------------ purchase orders
def pedidos():
    delivered = {}
    nfs = {}
    for n in NFE:
        if not n["pc"] or n["status"] == "cancelada":
            continue
        for i in NFEI[n["chave"]]:
            delivered[(n["pc"], i["insumo"])] = delivered.get((n["pc"], i["insumo"]), ZERO) + Decimal(i["quantidade"])
        nfs.setdefault(n["pc"], []).append(n["numero"])
    data = []
    for p in sorted(PEDIDOS, key=lambda x: int(x["pc"])):
        f = FORN[p["fornecedor"]]
        for i in PCI[p["pc"]]:
            q = Decimal(i["quantidade"])
            data.append([int(p["pc"]), dd(p["data"]), p["status"], OBRA_NOME[p["obra"]], int(f["sienge_credor"]),
                         D.safe(f["razao_social"]).upper(), p["comprador"], p["condicao_pagamento"], dd(p["previsao_entrega"]),
                         D.safe(p["local_entrega"]), int(i["seq"]), int(i["insumo"]), i["descricao"], i["unidade"], q,
                         money(i["preco_unitario"]), money(i["total"]), delivered.get((p["pc"], i["insumo"]), ZERO),
                         " / ".join(nfs.get(p["pc"], [])), f"{p['obra'][3:]}.{p['centro_custo']}"])
    hdr = ["Nº pedido", "Data do pedido", "Situação", "Obra", "Cód. fornecedor", "Fornecedor", "Comprador",
           "Condição de pagamento", "Previsão de entrega", "Local de entrega", "Item", "Cód. insumo", "Descrição do insumo",
           "Unid.", "Quantidade", "Preço unitário", "Valor total", "Qtd. entregue", "Nota(s) fiscal(is)", "Apropriação"]
    sh = sheet("Pedidos de compra", "Relatório de Pedidos de Compra - Itens",
               f"Filtros: Empresa 1 | Data do pedido de {fd(P0)} a {fd(P1)} | Todas as obras | Todos os compradores",
               "patricia.lima", hdr, data, money_cols=(15, 16), date_cols=(1, 8))
    path = SIENGE("Pedidos de compra 06-2026 a 11-2026.xlsx")
    D.xlsx(path, [sh], creator="Sienge", when=EMIT)
    return path, len(data)


# ------------------------------------------------------------------ cost centres
def centros():
    resp = {"OB-198": "si05", "OB-201": "si05", "OB-202": "si07", "OB-203": "si07"}
    data = [[1, "ADMINISTRACAO CENTRAL", "Administrativo", "Ativo", "Fernanda Costa", "", ""]]
    for oid, o in sorted(OBRAS.items(), key=lambda x: int(x[1]["sienge_obra"])):
        st = "Concluída" if oid == "OB-198" else "Em andamento"
        data.append([int(o["sienge_obra"]), D.safe(o["nome"]).upper(), "Obra", st, P(resp[oid])["name"], o["contrato"],
                     D.safe(CLI[o["cliente"]]["sienge_nome"])])
    for code, nome in [(2, "SUPRIMENTOS"), (3, "ENGENHARIA E ORCAMENTOS"), (4, "COMERCIAL"), (5, "DEPARTAMENTO PESSOAL")]:
        data.append([code, nome, "Administrativo", "Ativo", "", "", ""])
    data.sort(key=lambda r: r[0])
    hdr = ["Código", "Descrição", "Tipo", "Situação", "Responsável", "Contrato", "Cliente"]
    sh = sheet("Centros de custo", "Cadastro de Centros de Custo", "Filtros: Empresa 1 | Todos", "fernanda.costa", hdr, data)
    path = SIENGE("Centros de custo.xlsx")
    D.xlsx(path, [sh], creator="Sienge", when=EMIT)
    return path, len(data)


# ------------------------------------------------------------------ budget per site
def orcamento():
    sheets = []
    n = 0
    for oid in ("OB-201", "OB-202", "OB-203", "OB-198"):
        o = OBRAS[oid]
        items = [b for b in BUDGET[oid] if not b["item"].startswith("EX-")]
        total = sum(money(b["total"]) for b in items)
        data = []
        etapa = None
        k = 0
        for b in items:
            if b["etapa"] != etapa:
                etapa = b["etapa"]
                k += 1
                sub = sum(money(x["total"]) for x in items if x["etapa"] == etapa)
                data.append([f"{k:02d}", etapa.upper(), "", None, None, sub, (sub / total * 100).quantize(Decimal("0.01")), ""])
            origem = "Contrato" if b["origem"] == o["contrato"] else f"Aditivo {b['origem'][-2:]}"
            data.append([b["item"], b["descricao"], b["unidade"], Decimal(b["quantidade"]), money(b["preco_unitario"]),
                         money(b["total"]), (money(b["total"]) / total * 100).quantize(Decimal("0.01")), origem])
        data.append(["", "TOTAL DA OBRA", "", None, None, total, Decimal("100.00"), ""])
        sh = sheet(f"Obra {o['sienge_obra']}", f"Orçamento da obra {OBRA_NOME[oid]} - Planilha contratual (versão vigente)",
                   f"Filtros: Obra {o['sienge_obra']} | Data-base {o['reajuste_incc_base'] or '05/2026'} | Preços iniciais (sem reajuste)",
                   "gustavo.ribeiro", ["Item", "Descrição", "Unid.", "Quantidade", "Preço unitário", "Preço total", "% total", "Origem"],
                   data, money_cols=(4, 5), widths={"B": 70})
        sh["bold_rows"] = [0, 2, 6] + [7 + i for i, r in enumerate(data) if r[2] == ""]
        sheets.append(sh)
        n += len(data)
    path = SIENGE("Orçamento por obra - planilhas contratuais.xlsx")
    D.xlsx(path, sheets, creator="Sienge", when=EMIT)
    return path, n


# ------------------------------------------------------------------ supplier invoices booked
def notas_entrada():
    data = []
    for n in NFE:
        f = FORN[n["fornecedor"]]
        o = n["obra_pc"]
        data.append(["NF-e", int(n["numero"]), int(n["serie"]), n["chave"], dd(n["data_emissao"]), dd(n["data_emissao"]),
                     int(f["sienge_credor"]), D.safe(f["razao_social"]).upper(), f["cnpj"], int(n["pc"]) if n["pc"] else None,
                     OBRA_NOME[o], money(n["valor_produtos"]), money(n["frete"]), money(n["valor_nf"]), ZERO,
                     "Autorizada", "Lançada"])
    for s in NFSE_REC:
        f = FORN[s["fornecedor"]]
        data.append(["NFS-e", int(s["numero"]), 0, s["chave"], dd(s["data_emissao"]), dd(s["data_emissao"]),
                     int(f["sienge_credor"]), D.safe(f["razao_social"]).upper(), f["cnpj"], None, OBRA_NOME[s["obra"]],
                     money(s["valor_servicos"]), ZERO, money(s["valor_servicos"]),
                     money(s["inss_retido"]) + money(s["iss_retido"]), "Autorizada", "Lançada"])
    data.sort(key=lambda r: (r[4], r[7], r[1]))
    hdr = ["Modelo", "Número", "Série", "Chave de acesso", "Data emissão", "Data entrada", "Cód. fornecedor", "Fornecedor",
           "CNPJ", "Pedido", "Obra (apropriação)", "Valor produtos/serviços", "Frete", "Valor total", "Retenções",
           "Situação SEFAZ (na entrada)", "Status"]
    sh = sheet("Notas de entrada", "Relatório de Notas Fiscais de Entrada", f"Filtros: Empresa 1 | Entrada de {fd(P0)} a {fd(P1)}",
               "juliana.rocha", hdr, data, money_cols=(11, 12, 13, 14), date_cols=(4, 5), widths={"D": 50})
    path = SIENGE("Notas fiscais de entrada 06-2026 a 11-2026.xlsx")
    D.xlsx(path, [sh], creator="Sienge", when=EMIT)
    return path, len(data)


def run():
    out = [receber(), pagar(), pedidos(), centros(), orcamento(), notas_entrada()]
    return len(out)
