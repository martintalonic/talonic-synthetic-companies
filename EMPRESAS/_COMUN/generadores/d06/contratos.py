"""Contracts in Google Drive: construction contracts (empreitada) with their annexes, addenda (termos aditivos),
acceptance terms for Buritis, and the subcontracts (subempreitada). Texts in Brazilian Portuguese, figures from the truth."""
import os
import tempfile
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Spacer, KeepTogether

from .base import (D, Out, DRIVE, OBRAS, CLI, CLIENT_PEOPLE, BUDGET, ADIT, FORN, NFSE_REC, EMP, CNPJ, RAZAO, IM, R, dd,
                   dec, money, brl, fd, fecha_longa, qtd, P, ZERO, MESES)
from .letterhead import on_page_factory

CDIR = {"C1": "Lagoa Serena (Pampulha)", "C2": "Mantiqueira (Savassi)", "C3": "Vita Mater", "C4": "Alto Buritis (Ventura)"}
REPR = {"C1": ("Heitor Campos", "Diretor"), "C2": ("Marcelo Tavares Lins", "Sócio-administrador"),
        "C3": ("Dra. Cecília Prado", "Diretora clínica e sócia-administradora"), "C4": ("Paulo Ventura", "Diretor")}
EXTENSO_MESES = {6: "seis", 18: "dezoito", 24: "vinte e quatro", 27: "vinte e sete", 23: "vinte e três"}


def extenso(v):
    """Amount in words (reais), good enough for contract values."""
    v = Decimal(v).quantize(Decimal("0.01"))
    inteiro, cent = int(v), int((v - int(v)) * 100)
    u = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze",
         "quatorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove"]
    dz = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
    cn = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]

    def ate999(n):
        if n == 0:
            return ""
        if n == 100:
            return "cem"
        c, r = divmod(n, 100)
        parts = []
        if c:
            parts.append(cn[c])
        if r < 20 and r:
            parts.append(u[r])
        elif r:
            d, un = divmod(r, 10)
            parts.append(dz[d] + (" e " + u[un] if un else ""))
        return " e ".join(parts)
    mi, rest = divmod(inteiro, 1_000_000)
    mil, un = divmod(rest, 1000)
    parts = []
    if mi:
        parts.append(ate999(mi) + (" milhão" if mi == 1 else " milhões"))
    if mil:
        parts.append(("mil" if mil == 1 else ate999(mil) + " mil"))
    if un:
        parts.append(ate999(un))
    s = ", ".join(parts[:-1]) + (" e " if len(parts) > 1 and (un < 100 or un % 100 == 0) else (", " if len(parts) > 1 else "")) + parts[-1] if parts else "zero"
    s += " de reais" if (mi and not rest) else " reais"
    if cent:
        s += " e " + ate999(cent) + (" centavo" if cent == 1 else " centavos")
    return s


def P_(t, st="j", S=None):
    return D.P(t, st, S)


# ------------------------------------------------------------------ construction contract
def clauses(o, c):
    ad = [a for a in ADIT if a["obra"] == o["id"]]
    V = money(o["valor_contrato"])
    global_ = "global" in o["tipo_empreitada"]
    mat = D.num(dec(o["materiais_pct"]) * 100, 0)
    meses = int(o["meses"])
    ini = f"{o['inicio'][5:]}/{o['inicio'][:4]}"
    fis = CLIENT_PEOPLE[o["cliente"]][0]
    cl = []
    cl.append(("CLÁUSULA PRIMEIRA - DO OBJETO", [
        f"1.1. O presente contrato tem por objeto a execução, pela CONTRATADA, sob o regime de {o['tipo_empreitada'].lower()}, "
        f"das obras e serviços de engenharia do empreendimento denominado \"{o['nome']}\", situado na {o['endereco']}, "
        f"Belo Horizonte/MG, CEP {o['cep']} ({o['descricao'].lower()}), conforme projetos, memorial descritivo, planilha "
        f"orçamentária e cronograma físico-financeiro que integram este instrumento.",
        "1.2. " + ("Estão incluídos no objeto o fornecimento de todos os materiais, mão de obra, equipamentos, ferramentas, "
                   "transporte, administração local e demais insumos necessários à completa execução da obra."
                   if global_ else
                   "Estão incluídos no objeto a execução da estrutura de concreto armado e protendido, das vedações, da "
                   "impermeabilização, dos revestimentos, da fachada, dos pisos, da pintura e dos acabamentos, com fornecimento "
                   "dos respectivos materiais. Não estão incluídos as fundações, os elevadores e as instalações prediais "
                   "(elétricas, hidráulicas, de ar-condicionado e de combate a incêndio), contratados diretamente pela CONTRATANTE "
                   "com terceiros, cabendo à CONTRATADA a coordenação física das frentes de trabalho no canteiro."),
        "1.3. A execução observará as normas técnicas da ABNT aplicáveis, em especial a NBR 15575 (desempenho), a NBR 6118 "
        "(estruturas de concreto) e a NR-18 (condições de segurança e saúde no trabalho na indústria da construção).",
    ]))
    cl.append(("CLÁUSULA SEGUNDA - DOS DOCUMENTOS INTEGRANTES", [
        "2.1. Integram o presente contrato, como se nele transcritos: Anexo I - Planilha orçamentária contratual; Anexo II - "
        "Cronograma físico-financeiro; Anexo III - Memorial descritivo resumido; Anexo IV - Relação de projetos (revisão "
        "vigente na data da assinatura).",
        "2.2. Em caso de divergência entre os documentos, prevalecerá o disposto neste instrumento, seguido dos projetos, "
        "do memorial descritivo e da planilha orçamentária, nesta ordem.",
    ]))
    cl.append(("CLÁUSULA TERCEIRA - DO PREÇO", [
        f"3.1. Pela execução do objeto, a CONTRATANTE pagará à CONTRATADA o valor global de {brl(V)} ({extenso(V)}), "
        f"a preços da data-base do orçamento"
        + (f" ({o['reajuste_incc_base'][5:]}/{o['reajuste_incc_base'][:4]})" if o["reajuste_incc_base"] else "") + ".",
        f"3.2. O preço é formado pelos preços unitários da planilha do Anexo I e remunera integralmente os serviços, "
        f"incluídos encargos sociais e trabalhistas, BDI, tributos e despesas indiretas. Para fins tributários, o valor dos "
        f"materiais fornecidos e aplicados na obra corresponde a {mat}% (por cento) do preço, e o da mão de obra, ao restante.",
        "3.3. As quantidades da planilha são estimativas: serão pagas as quantidades efetivamente executadas e medidas, "
        "limitadas às quantidades contratadas, salvo alteração formalizada nos termos da Cláusula Décima Primeira.",
    ]))
    cl.append(("CLÁUSULA QUARTA - DAS MEDIÇÕES", [
        "4.1. Os serviços serão medidos mensalmente, considerando o período do dia 26 (vinte e seis) do mês anterior ao dia "
        "25 (vinte e cinco) do mês de referência.",
        "4.2. A CONTRATADA apresentará à fiscalização da CONTRATANTE, até o 2º (segundo) dia útil subsequente ao "
        "encerramento do período, o Boletim de Medição (BM) com a respectiva memória de cálculo, indicando para cada item a "
        "quantidade contratada, a quantidade medida no período e a quantidade acumulada.",
        f"4.3. A fiscalização terá até 5 (cinco) dias úteis para aprovar o BM ou apontar divergências. Os itens "
        f"controversos poderão ser glosados, sem prejuízo da aprovação dos demais.",
        "4.4. Não serão medidos serviços não previstos na planilha contratual ou em termo aditivo devidamente assinado.",
    ]))
    due = {"C1": 25, "C2": 30, "C3": 15, "C4": 20}[o["cliente"]]
    ret = ["5.3. A CONTRATANTE, na condição de substituta tributária, reterá o ISSQN devido ao Município de Belo Horizonte, "
           "calculado sobre o valor do serviço deduzido o valor dos materiais aplicados (Cláusula 3.2)."]
    if o["inss_retencao_11"] == "true":
        ret.append("5.4. Por se tratar de empreitada parcial, a CONTRATANTE reterá 11% (onze por cento) do valor da mão de "
                   "obra discriminado na nota fiscal, correspondente a 55% (cinquenta e cinco por cento) do valor bruto, "
                   "nos termos do art. 31 da Lei nº 8.212/1991 e da regulamentação da Receita Federal do Brasil.")
    else:
        ret.append("5.4. Tratando-se de empreitada total contratada diretamente pelo dono da obra, não se aplica a retenção de "
                   "11% para a Previdência Social, cabendo à CONTRATADA comprovar mensalmente o recolhimento das "
                   "contribuições relativas ao pessoal alocado na obra (CNO informado na nota fiscal).")
    cl.append(("CLÁUSULA QUINTA - DO FATURAMENTO E DO PAGAMENTO", [
        "5.1. Aprovado o BM, a CONTRATADA emitirá a Nota Fiscal de Serviços eletrônica (NFS-e) pelo valor bruto da medição, "
        "indicando o número do contrato, o período, o número do BM e o Cadastro Nacional de Obras (CNO).",
        f"5.2. O pagamento será efetuado em até {due} ({ {15: 'quinze', 20: 'vinte', 25: 'vinte e cinco', 30: 'trinta'}[due]}) dias "
        f"corridos da emissão da NFS-e, mediante transferência para a conta da CONTRATADA no {EMP['banco']['nome']}, "
        f"agência {EMP['banco']['agencia']}, conta corrente {EMP['banco']['conta']}.",
    ] + ret + [
        "5.5. O atraso no pagamento sujeitará a CONTRATANTE a multa de 2% (dois por cento) e juros de 1% (um por cento) "
        "ao mês, pro rata die, sobre o valor em atraso, corrigido pelo INCC-DI.",
    ]))
    if o["reajuste_incc_base"]:
        cl.append(("CLÁUSULA SEXTA - DO REAJUSTE", [
            f"6.1. Os preços serão reajustados anualmente pela variação do Índice Nacional de Custo da Construção - "
            f"Disponibilidade Interna (INCC-DI), tomando-se como índice inicial (I0) o do mês da data-base do orçamento "
            f"({o['reajuste_incc_base'][5:]}/{o['reajuste_incc_base'][:4]}).",
            "6.2. O reajuste incidirá sobre as parcelas medidas a partir do mês seguinte ao aniversário da data-base, "
            "aplicando-se a fórmula R = V x (I / I0 - 1), em que V é o valor medido a preços iniciais e I o índice do mês do "
            "aniversário.",
            "6.3. O valor do reajuste será demonstrado em cada Boletim de Medição, em linha própria.",
        ]))
    else:
        cl.append(("CLÁUSULA SEXTA - DA IRREAJUSTABILIDADE", [
            f"6.1. Considerando o prazo de execução de {meses} meses, os preços são fixos e irreajustáveis."]))
    if o["caucao_5pct"] == "true":
        cl.append(("CLÁUSULA SÉTIMA - DA GARANTIA DE EXECUÇÃO (CAUÇÃO)", [
            "7.1. A CONTRATANTE reterá, de cada pagamento, 5% (cinco por cento) do valor bruto da medição, a título de "
            "caução para garantia da boa execução do contrato.",
            "7.2. A caução será devolvida em até 30 (trinta) dias da assinatura do Termo de Recebimento Definitivo, sem "
            "correção, deduzidos eventuais valores devidos pela CONTRATADA e apurados em processo regular.",
        ]))
    else:
        cl.append(("CLÁUSULA SÉTIMA - DAS GARANTIAS", [
            "7.1. Dispensada a caução contratual, a CONTRATADA responderá pela correção dos vícios apontados no "
            "recebimento provisório no prazo de 30 (trinta) dias."]))
    cl.append(("CLÁUSULA OITAVA - DOS PRAZOS", [
        f"8.1. O prazo de execução é de {meses} ({EXTENSO_MESES.get(meses, str(meses))}) meses, contados a partir de "
        f"{ini}, conforme Ordem de Serviço, observadas as etapas do cronograma do Anexo II.",
        "8.2. Os dias de chuva que impeçam a execução de serviços externos, devidamente registrados no Diário de Obra e "
        "aceitos pela fiscalização, poderão ensejar a prorrogação do prazo, mediante termo aditivo.",
        "8.3. O atraso injustificado sujeitará a CONTRATADA a multa de 0,1% (um décimo por cento) do valor do contrato "
        "por dia, limitada a 10% (dez por cento).",
    ]))
    cl.append(("CLÁUSULA NONA - DAS OBRIGAÇÕES DA CONTRATADA", [
        "9.1. Executar os serviços com pessoal próprio ou subempreitado, sob sua inteira responsabilidade técnica, "
        "trabalhista e previdenciária, mantendo no canteiro engenheiro residente e mestre de obras.",
        "9.2. Manter no canteiro o Diário de Obra, preenchido diariamente, com registro das condições do tempo, do "
        "efetivo, dos serviços executados, das ocorrências e das visitas, à disposição da fiscalização.",
        "9.3. Registrar a Anotação de Responsabilidade Técnica (ART) junto ao CREA-MG e matricular a obra no Cadastro "
        "Nacional de Obras (CNO).",
        "9.4. Cumprir as normas de segurança e medicina do trabalho, fornecendo EPI e mantendo o PGR e o PCMSO da obra.",
        "9.5. Contratar seguro de riscos de engenharia e de responsabilidade civil, com cobertura mínima equivalente a "
        "30% (trinta por cento) do valor do contrato, durante todo o prazo de execução.",
        "9.6. Responder, nos termos do art. 618 do Código Civil, pela solidez e segurança da obra durante 5 (cinco) anos.",
    ]))
    cl.append(("CLÁUSULA DÉCIMA - DAS OBRIGAÇÕES DA CONTRATANTE", [
        "10.1. Disponibilizar os projetos executivos aprovados e o terreno livre e desimpedido.",
        f"10.2. Designar fiscal de obra com poderes para aprovar medições e acompanhar a execução. Fica designada, nesta "
        f"data, {fis['name']} ({fis['role']}).",
        "10.3. Efetuar os pagamentos nos prazos contratados.",
    ]))
    cl.append(("CLÁUSULA DÉCIMA PRIMEIRA - DAS ALTERAÇÕES E SERVIÇOS EXTRAS", [
        "11.1. Qualquer acréscimo, supressão ou modificação de serviços, especificações ou projetos somente terá validade "
        "se formalizado em termo aditivo assinado pelos representantes legais das partes, contendo a descrição do serviço, "
        "as quantidades, os preços e o impacto no prazo.",
        "11.2. Os preços dos serviços acrescidos serão os da planilha contratual; não existindo, serão compostos a partir dos "
        "insumos da planilha e submetidos à aprovação prévia da CONTRATANTE.",
        "11.3. Solicitações da fiscalização registradas em e-mail, Diário de Obra ou aplicativos de mensagens não "
        "substituem o termo aditivo e não autorizam, por si só, a medição do serviço.",
        "11.4. As supressões acordadas serão excluídas da planilha por termo aditivo, deixando de ser medidas a partir da "
        "data do acordo.",
    ]))
    cl.append(("CLÁUSULA DÉCIMA SEGUNDA - DO RECEBIMENTO DA OBRA", [
        "12.1. Concluídos os serviços, a obra será recebida provisoriamente, mediante termo circunstanciado com a lista de "
        "pendências, e definitivamente em até 60 (sessenta) dias, após a correção das pendências e a obtenção do "
        "habite-se, quando aplicável.",
    ]))
    cl.append(("CLÁUSULA DÉCIMA TERCEIRA - DA RESCISÃO", [
        "13.1. O contrato poderá ser rescindido por inadimplemento de qualquer das partes, não sanado em 15 (quinze) dias "
        "da notificação, por falência ou recuperação judicial, ou por paralisação injustificada da obra por mais de 30 dias.",
        "13.2. Na rescisão, serão pagos os serviços executados e medidos até a data da rescisão, deduzidos os valores "
        "eventualmente devidos pela parte que lhe deu causa.",
    ]))
    cl.append(("CLÁUSULA DÉCIMA QUARTA - DA PROTEÇÃO DE DADOS E DA CONFIDENCIALIDADE", [
        "14.1. As partes tratarão os dados pessoais a que tiverem acesso em razão deste contrato de acordo com a Lei nº "
        "13.709/2018 (LGPD), exclusivamente para a sua execução.",
    ]))
    cl.append(("CLÁUSULA DÉCIMA QUINTA - DO FORO", [
        "15.1. Fica eleito o foro da Comarca de Belo Horizonte/MG para dirimir quaisquer questões oriundas deste contrato, "
        "com renúncia a qualquer outro, por mais privilegiado que seja.",
        "E, por estarem assim justas e contratadas, as partes assinam o presente instrumento em 2 (duas) vias de igual teor, "
        "na presença das testemunhas abaixo.",
    ]))
    return cl


def contract_story(o, signed=True):
    c = CLI[o["cliente"]]
    S = D.styles(9.2, "Times")
    st = [D.P(f"CONTRATO DE EMPREITADA Nº {o['contrato']}", "h1", S),
          D.P(f"{o['tipo_empreitada'].upper()} - {o['nome'].upper()}", "b", S), Spacer(1, 4 * mm)]
    rp, rc = REPR[o["cliente"]]
    st.append(D.P(f"Pelo presente instrumento particular, de um lado, <b>{c['razao_social']}</b>, pessoa jurídica de direito "
                  f"privado, inscrita no CNPJ sob o nº {c['cnpj']}, com sede na {c['endereco']}, Belo Horizonte/MG, CEP {c['cep']}, "
                  f"neste ato representada por {rp}, {rc}, doravante denominada <b>CONTRATANTE</b>; e, de outro lado, "
                  f"<b>{RAZAO}</b>, inscrita no CNPJ sob o nº {CNPJ} e na Inscrição Municipal de Belo Horizonte sob o nº {IM}, "
                  f"com sede na {EMP['endereco']}, Belo Horizonte/MG, CEP {EMP['cep']}, neste ato representada por seu "
                  f"diretor-presidente, Ricardo Almeida, doravante denominada <b>CONTRATADA</b>, têm entre si justo e "
                  f"contratado o seguinte:", "j", S, markup=True))
    for title, paras in clauses(o, c):
        st.append(D.P(title, "h3", S))
        for p in paras:
            st.append(D.P(p, "j", S))
    d = dd(o["assinatura"])
    st.append(Spacer(1, 4 * mm))
    st.append(D.P(f"Belo Horizonte, {fecha_longa(d)}.", "n", S))
    st.append(Spacer(1, 8 * mm))
    sig = [[D.Signature(("ct", o["id"], 1)) if signed else "", D.Signature(("ct", o["id"], 2)) if signed else ""],
           ["_________________________________", "_________________________________"],
           [f"{c['razao_social']}\n{rp} - {rc}", f"{RAZAO}\nRicardo Almeida - Diretor-presidente"],
           ["", ""],
           [D.Signature(("ct", o["id"], 3), w=35 * mm) if signed else "", D.Signature(("ct", o["id"], 4), w=35 * mm) if signed else ""],
           ["Testemunha: Beatriz Araújo\nCPF 041.338.926-07", f"Testemunha: {CLIENT_PEOPLE[o['cliente']][-1]['name']}"]]
    st.append(KeepTogether(D.table(sig, [85 * mm, 85 * mm], header=False, font_size=8.5, S=S, grid=False)))
    # Annex I: budget
    st.append(PageBreak())
    st.append(D.P("ANEXO I - PLANILHA ORÇAMENTÁRIA CONTRATUAL", "h2", S))
    rows = [["Item", "Descrição", "Un.", "Quant.", "Preço unit. (R$)", "Total (R$)"]]
    bold = []
    et = None
    items = [b for b in BUDGET[o["id"]] if b["origem"] == o["contrato"]]
    for b in items:
        if b["etapa"] != et:
            et = b["etapa"]
            rows.append(["", et.upper(), "", "", "", D.num(sum(money(x["total"]) for x in items if x["etapa"] == et))])
            bold.append(len(rows) - 1)
        rows.append([b["item"], b["descricao"], b["unidade"], qtd(b["quantidade"], b["unidade"]), D.num(money(b["preco_unitario"])),
                     D.num(money(b["total"]))])
    rows.append(["", "VALOR GLOBAL", "", "", "", D.num(money(o["valor_contrato"]))])
    bold.append(len(rows) - 1)
    st.append(D.table(rows, [11 * mm, 92 * mm, 10 * mm, 18 * mm, 22 * mm, 25 * mm], right=(3, 4, 5), font_size=7, S=S, bold_rows=bold))
    # Annex II: schedule by stage and quarter
    st.append(PageBreak())
    st.append(D.P("ANEXO II - CRONOGRAMA FÍSICO-FINANCEIRO (RESUMO POR ETAPA)", "h2", S))
    st.append(cron_table(o, S))
    # Annex III: memorial
    st.append(Spacer(1, 5 * mm))
    st.append(D.P("ANEXO III - MEMORIAL DESCRITIVO RESUMIDO", "h2", S))
    for t in memorial(o):
        st.append(D.P(t, "j", S))
    st.append(D.P("ANEXO IV - RELAÇÃO DE PROJETOS", "h2", S))
    projs = ["Arquitetura - executivo (R03)", "Estrutura de concreto (R05)", "Fundações (R02)", "Instalações elétricas (R02)",
             "Instalações hidrossanitárias (R02)", "Impermeabilização (R01)", "Paisagismo (R01)", "Esquadrias (R02)"]
    if o["id"] == "OB-203":
        projs = ["Arquitetura - layout de reforma (R04)", "Instalações elétricas e lógica (R02)", "Gases medicinais (R01)",
                 "Ar-condicionado - infraestrutura (R01)", "Comunicação visual (R00)"]
    st.append(D.table([["Disciplina / revisão"]] + [[p] for p in projs], [120 * mm], font_size=8, S=S))
    return st


def cron_table(o, S):
    from .obras import plan_by_stage
    plan, months_ = plan_by_stage(o["id"])
    qs = []
    for k in range(0, len(months_), 3):
        qs.append(months_[k:k + 3])
    hdr = ["Etapa", "Valor (R$)"] + [f"{q[0][5:]}/{q[0][2:4]}–{q[-1][5:]}/{q[-1][2:4]}" for q in qs]
    rows = [hdr]
    for et, vals in plan.items():
        tot = sum(vals.values())
        rows.append([et, D.num(tot)] + [D.num(sum(vals.get(mm_, ZERO) for mm_ in q) / tot * 100, 1) + "%" if tot else "" for q in qs])
    w = [45 * mm, 24 * mm] + [max(9 * mm, (175 - 69) * mm / len(qs))] * len(qs)
    return D.table(rows, w, right=tuple(range(1, len(hdr))), font_size=6.3, S=S)


def memorial(o):
    if o["id"] == "OB-203":
        return ["Reforma de clínica em funcionamento, executada por pavimento, com isolamento das áreas em obra por divisórias "
                "estanques, pressão negativa e controle de poeira conforme orientação do serviço de controle de infecção.",
                "Pisos em manta vinílica hospitalar de 2 mm com rodapé curvo; paredes com pintura epóxi nas áreas críticas; "
                "forro de gesso acartonado com acabamento liso; portas de correr hospitalares com visor.",
                "Instalações elétricas refeitas com quadros por pavimento, circuitos de tomadas de uso hospitalar e "
                "aterramento; gases medicinais (oxigênio, ar comprimido e vácuo) em cobre."]
    base = ["Estrutura em concreto armado moldado in loco, com lajes maciças" + (" protendidas" if o["id"] == "OB-202" else "")
            + ", concreto usinado bombeável e aço CA-50/CA-60, conforme projeto estrutural.",
            "Vedações em blocos " + ("de concreto" if o["id"] == "OB-202" else "cerâmicos") + ", com vergas e contravergas "
            "pré-moldadas; revestimento interno em reboco e gesso liso; áreas molhadas com revestimento cerâmico até o teto.",
            "Impermeabilização com manta asfáltica de 4 mm nas lajes expostas e argamassa polimérica nas áreas molhadas.",
            "Pisos em porcelanato retificado assentado sobre contrapiso; esquadrias de alumínio anodizado com vidros "
            "conforme projeto; pintura em látex acrílico."]
    return base


def build_contract(o):
    folder = DRIVE("Contratos de empreitada", CDIR[o["cliente"]])
    names = {"OB-201": "Contrato CT-2025-002 Lagoa Serena - Mirante Pampulha (assinado).pdf",
             "OB-202": "CT-2025-011_Mantiqueira_Savassi_Corporate_assinado_digitalmente.pdf",
             "OB-203": "Contrato empreitada Vita Mater - assinado.pdf",
             "OB-198": "Contrato Alto Buritis CT-2024-007 - via assinada.pdf"}
    path = os.path.join(folder, names[o["id"]])
    st = contract_story(o)
    kw = dict(title=f"Contrato {o['contrato']}", author="Beatriz Araújo", creator="Microsoft Word",
              on_page=on_page_factory(f"Contrato {o['contrato']}"), margins=(22, 20, 28, 20), page_numbers="Página {p} de {n}")
    out = [path]
    if o["id"] == "OB-202":
        st.append(Spacer(1, 6 * mm))
        st.append(D.P(f"Documento assinado eletronicamente por Marcelo Tavares Lins e Ricardo Almeida em {fd(dd(o['assinatura']))}, "
                      f"com certificado digital ICP-Brasil. Código de verificação: {D.h('ass', o['id'], n=8).upper()}-"
                      f"{D.h('ass2', o['id'], n=4).upper()}.", "s", D.styles(8)))
        D.build_pdf(path, st, **kw)
    else:
        with tempfile.TemporaryDirectory() as td:
            clean = os.path.join(td, "c.pdf")
            D.build_pdf(clean, st, **kw)
            D.scan(clean, path, ("ctscan", o["id"]), when=dd(o["assinatura"]))
    if o["id"] == "OB-203":  # the draft the lawyer sent, kept next to the signed copy
        draft = os.path.join(folder, "Minuta contrato Vita Mater v3 (revisão jurídico).docx")
        blocks = [("h1", f"MINUTA - CONTRATO DE EMPREITADA Nº {o['contrato']}"), ("meta", "Versão 3 - revisão Beatriz Araújo - 06/05/2026")]
        for title, paras in clauses(o, CLI[o["cliente"]]):
            blocks.append(("h3", title))
            for p in paras:
                blocks.append(("p", p))
        D.docx(draft, blocks, title="Minuta contrato Vita Mater", author="Beatriz Araújo", when=dd("2026-05-06"))
        out.append(draft)
    return out


# ------------------------------------------------------------------ addenda
def build_aditivo(a):
    o = OBRAS[a["obra"]]
    c = CLI[o["cliente"]]
    S = D.styles(9.2, "Times")
    n = int(a["numero"])
    rp, rc = REPR[o["cliente"]]
    ordinal = {1: "PRIMEIRO", 2: "SEGUNDO", 3: "TERCEIRO"}[n]
    st = [D.P(f"{ordinal} TERMO ADITIVO AO CONTRATO DE EMPREITADA Nº {o['contrato']}", "h1", S), Spacer(1, 3 * mm),
          D.P(f"CONTRATANTE: {c['razao_social']}, CNPJ {c['cnpj']}, representada por {rp}, {rc}.", "j", S),
          D.P(f"CONTRATADA: {RAZAO}, CNPJ {CNPJ}, representada por Ricardo Almeida, diretor-presidente.", "j", S),
          D.P("As partes acima qualificadas resolvem celebrar o presente Termo Aditivo, mediante as cláusulas e condições "
              "seguintes:", "j", S),
          D.P("CLÁUSULA PRIMEIRA - DO OBJETO", "h3", S), D.P(f"1.1. {a['objeto']}.", "j", S)]
    items = [b for b in BUDGET[a["obra"]] if b["origem"] == a["id"]]
    if items:
        rows = [["Item", "Descrição", "Un.", "Quant.", "Preço unit. (R$)", "Total (R$)"]]
        for b in items:
            rows.append([b["item"], b["descricao"], b["unidade"], qtd(b["quantidade"], b["unidade"]), D.num(money(b["preco_unitario"])),
                         D.num(money(b["total"]))])
        st.append(D.table(rows, [12 * mm, 88 * mm, 10 * mm, 16 * mm, 22 * mm, 24 * mm], right=(3, 4, 5), font_size=7.5, S=S))
        st.append(D.P("CLÁUSULA SEGUNDA - DO VALOR", "h3", S))
        tot_prev = money(o["valor_contrato"]) + sum(money(x["valor"]) for x in ADIT if x["obra"] == a["obra"] and int(x["numero"]) < n)
        st.append(D.P(f"2.1. O valor do contrato fica acrescido de {brl(a['valor'])} ({extenso(money(a['valor']))}), a preços da "
                      f"data-base, passando de {brl(tot_prev)} para {brl(tot_prev + money(a['valor']))}.", "j", S))
        st.append(D.P("2.2. Os serviços acrescidos serão medidos e faturados nas mesmas condições do contrato, inclusive quanto "
                      "às retenções e ao reajuste.", "j", S))
        st.append(D.P("CLÁUSULA TERCEIRA - DO PRAZO", "h3", S))
        st.append(D.P("3.1. O presente aditivo não altera o prazo de execução contratual.", "j", S))
    elif "INCC" in a["objeto"]:
        fac = None
        st.append(D.P("CLÁUSULA SEGUNDA - DO REAJUSTE", "h3", S))
        st.append(D.P("2.1. Fica registrado o reajuste anual previsto na Cláusula Sexta, a ser aplicado sobre as parcelas medidas a "
                      "partir de março de 2026, conforme demonstrativo apresentado pela CONTRATADA e conferido pela fiscalização.", "j", S))
    st.append(D.P("CLÁUSULA FINAL - DA RATIFICAÇÃO", "h3", S))
    st.append(D.P("Permanecem inalteradas e em pleno vigor as demais cláusulas e condições do contrato original e de seus "
                  "aditivos anteriores, que não conflitem com o presente instrumento.", "j", S))
    st.append(Spacer(1, 4 * mm))
    st.append(D.P(f"Belo Horizonte, {fecha_longa(dd(a['data']))}.", "n", S))
    st.append(Spacer(1, 8 * mm))
    st.append(D.table([[D.Signature(("ad", a["id"], 1)), D.Signature(("ad", a["id"], 2))],
                       ["_____________________________", "_____________________________"],
                       [f"{c['razao_social']}\n{rp}", f"{RAZAO}\nRicardo Almeida"]], [85 * mm, 85 * mm], header=False,
                      font_size=8.5, S=S, grid=False))
    folder = DRIVE("Contratos de empreitada", CDIR[o["cliente"]])
    nm = {"AD-201-01": "1o Aditivo CT-2025-002 (esquadrias).pdf", "AD-201-02": "2o aditivo - reajuste INCC mar-26.pdf",
          "AD-201-03": "Aditivo 3 Pampulha - porcelanato 80x80 assinado.pdf", "AD-202-01": "Aditivo 01 Savassi - brises ACM.pdf",
          "AD-203-01": "ADITIVO 1 - BLINDAGEM RX - VITA MATER.pdf", "AD-198-01": "Termo aditivo 01 - prorrogação prazo Buritis.pdf"}[a["id"]]
    path = os.path.join(folder, nm)
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        D.build_pdf(clean, st, title=nm, author="Beatriz Araújo", creator="Microsoft Word", on_page=on_page_factory(f"Termo aditivo {n} - {o['contrato']}"),
                    margins=(22, 20, 28, 20), page_numbers="Página {p} de {n}")
        D.scan(clean, path, ("adscan", a["id"]), when=dd(a["data"]))
    return path


# ------------------------------------------------------------------ Buritis acceptance terms
def build_termos():
    o = OBRAS["OB-198"]
    c = CLI["C4"]
    S = D.styles(9.5, "Times")
    out = []
    from .base import RES
    for kind, d, extra in [("PROVISÓRIO", "2026-07-31", [
            "Foram vistoriadas as unidades privativas e as áreas comuns, sendo constatadas as pendências relacionadas no "
            "anexo (47 itens), a serem corrigidas pela CONTRATADA no prazo de 60 dias: ajustes de rejunte em 12 unidades, "
            "regulagem de esquadrias em 9 unidades, retoques de pintura nas escadas, limpeza fina da fachada, "
            "complementação do paisagismo do recuo frontal e entrega dos manuais e do as built."]),
            ("DEFINITIVO", "2026-09-30", [
            "Verificada a correção das pendências do Termo de Recebimento Provisório, com exceção das indicadas abaixo, "
            "as partes dão a obra por definitivamente recebida, iniciando-se nesta data os prazos de garantia legais.",
            "Pendências remanescentes: (i) infiltração na junta de dilatação da garagem (1º subsolo); (ii) troca de 3 "
            "vidros riscados no hall; (iii) fissuras no muro de divisa lateral. A CONTRATADA se compromete a concluí-las "
            "até 30/11/2026."])]:
        st = [D.P(f"TERMO DE RECEBIMENTO {kind} DE OBRA", "h1", S), Spacer(1, 3 * mm),
              D.P(f"Contrato: {o['contrato']} - {o['nome']}, {o['endereco']}, Belo Horizonte/MG.", "j", S),
              D.P(f"Contratante: {c['razao_social']} (CNPJ {c['cnpj']}). Contratada: {RAZAO} (CNPJ {CNPJ}).", "j", S),
              D.P(f"Em {fecha_longa(dd(d))}, os representantes das partes, abaixo assinados, procederam à vistoria da obra "
                  f"objeto do contrato acima referido.", "j", S)]
        st += [D.P(t, "j", S) for t in extra]
        if kind == "DEFINITIVO":
            st.append(D.P("A devolução da caução contratual observará a Cláusula Sétima do contrato.", "j", S))
        st.append(Spacer(1, 10 * mm))
        st.append(D.table([[D.Signature(("tr", kind, 1)), D.Signature(("tr", kind, 2))],
                           ["Paulo Ventura - Ventura Incorporadora", "Carlos Pereira - Construtora Serra do Ipê"]],
                          [85 * mm, 85 * mm], header=False, font_size=8.5, S=S, grid=False))
        path = DRIVE("Contratos de empreitada", CDIR["C4"], f"Termo de recebimento {kind.lower().replace('ó', 'o')} Alto Buritis.pdf")
        with tempfile.TemporaryDirectory() as td:
            clean = os.path.join(td, "c.pdf")
            D.build_pdf(clean, st, title="", on_page=on_page_factory("Termo de recebimento"), margins=(22, 20, 28, 20))
            D.scan(clean, path, ("termo", kind), when=dd(d))
        out.append(path)
    return out


# ------------------------------------------------------------------ subcontracts
SUB_SCOPE = {  # same scope and shares as verdad_06 (SUB_SCOPE): share of the client's unit price paid to the subcontractor
    "F12": [("OB-202", ["3.2", "5.3"], "0.38"), ("OB-201", ["8.2"], "0.40"), ("OB-203", ["3.1", "2.1"], "0.36")],
    "F13": [("OB-201", ["5.1", "5.2", "5.3"], "0.30"), ("OB-203", ["2.2"], "0.34")],
    "F14": [("OB-201", ["6.1", "6.2", "6.3"], "0.32"), ("OB-203", ["2.3", "2.4"], "0.33")],
    "F15": [("OB-201", ["11.1", "11.2"], "0.42"), ("OB-202", ["8.1", "8.2"], "0.42"), ("OB-198", ["10.1"], "0.40"), ("OB-203", ["3.4"], "0.38")],
    "F16": [("OB-201", ["7.1", "7.2", "EX-01"], "0.36"), ("OB-202", ["4.1", "4.2"], "0.36")],
    "F19": [("OB-201", ["3.2", "3.3", "4.1", "4.2", "8.1", "9.1"], "0.27"), ("OB-202", ["2.2", "2.3", "3.1", "5.1"], "0.27")],
}
SUB_TEXT = {
    "F12": "execução de paredes, shafts e forros em drywall e gesso acartonado, incluindo estruturação metálica, placas, isolamento acústico, tratamento de juntas e acabamento para pintura",
    "F13": "execução de instalações elétricas, de telecomunicações e lógica, incluindo infraestrutura embutida, enfiação, montagem de quadros e testes",
    "F14": "execução de instalações hidrossanitárias, de gás e de águas pluviais, incluindo testes de estanqueidade e pressão",
    "F15": "execução de serviços de pintura interna e externa, incluindo preparação de superfícies, selador, massa, lixamento e acabamento",
    "F16": "execução de serviços de impermeabilização com manta asfáltica, argamassa polimérica e cristalizante, incluindo regularização, testes de estanqueidade e proteção mecânica",
    "F19": "fornecimento de mão de obra especializada para armação, fôrmas, alvenaria, reboco e contrapiso, sob a coordenação do mestre de obras da CONTRATANTE",
}
SUB_DATE = {"F12": "2025-10-01", "F13": "2025-12-03", "F14": "2025-12-03", "F15": "2026-02-16", "F16": "2026-01-12", "F19": "2025-06-02"}


def build_sub(fcode):
    f = FORN[fcode]
    S = D.styles(9.4, "Times")
    obras = [o for o, _, _ in SUB_SCOPE[fcode]]
    d = SUB_DATE[fcode]
    num = f"SUB-{d[:4]}-{int(f['sienge_credor']) - 400:03d}"
    scope = SUB_TEXT[fcode]
    st = [D.P(f"CONTRATO DE SUBEMPREITADA DE SERVIÇOS Nº {num}", "h1", S), Spacer(1, 3 * mm),
          D.P(f"<b>CONTRATANTE:</b> {RAZAO}, inscrita no CNPJ sob o nº {CNPJ} e na Inscrição Municipal de Belo Horizonte sob o nº {IM}, "
              f"com sede na {EMP['endereco']}, Belo Horizonte/MG, CEP {EMP['cep']}, neste ato representada por seu diretor de "
              f"engenharia, Eduardo Martins.", "j", S, markup=True),
          D.P(f"<b>SUBEMPREITEIRA:</b> {f['razao_social']}, inscrita no CNPJ sob o nº {f['cnpj']} e na Inscrição Municipal sob o nº "
              f"{f['im']}, com sede na {f['endereco']}, {f['cidade']}/MG, CEP {f['cep']}, " +
              ("optante pelo Simples Nacional, " if f["crt"] == "1" else "") +
              f"neste ato representada por seu sócio-administrador, {f['contato']}.", "j", S, markup=True),
          D.P("As partes têm entre si justo e contratado o presente contrato de subempreitada, que se regerá pelas cláusulas "
              "seguintes e pelos artigos 610 a 626 do Código Civil.", "j", S)]
    cl = [
        ("CLÁUSULA PRIMEIRA - DO OBJETO", [
            f"1.1. Constitui objeto deste contrato a {scope}, nas obras da CONTRATANTE indicadas a seguir e nas que vierem a ser "
            f"incluídas por ordem de serviço: " + "; ".join(f"{OBRAS[o]['nome']} ({OBRAS[o]['endereco']}, Belo Horizonte/MG)" for o in obras) + ".",
            "1.2. Os serviços serão executados de acordo com os projetos executivos, o memorial descritivo, as normas técnicas da "
            "ABNT aplicáveis e as instruções do engenheiro responsável pela obra, que prevalecerão em caso de dúvida.",
            "1.3. A SUBEMPREITEIRA declara ter vistoriado os locais de execução e conhecer as condições de acesso, de "
            "armazenamento e de trabalho nos canteiros, não podendo alegar desconhecimento para pleitear acréscimos."]),
        ("CLÁUSULA SEGUNDA - DOS PREÇOS", [
            "2.1. Os serviços serão remunerados pelos preços unitários do Anexo I, que incluem mão de obra, encargos sociais e "
            "trabalhistas, ferramentas, equipamentos de pequeno porte, EPI, transporte do pessoal, alimentação fora do refeitório "
            "da obra, tributos e lucro da SUBEMPREITEIRA.",
            "2.2. Os materiais principais serão fornecidos pela CONTRATANTE, salvo indicação diferente no Anexo I. Os materiais de "
            "consumo (discos, brocas, fitas, buchas e similares) correm por conta da SUBEMPREITEIRA.",
            "2.3. Os preços são fixos e irreajustáveis por 12 (doze) meses. Após esse prazo, poderão ser revistos por acordo escrito, "
            "tomando como referência o INCC-DI - mão de obra."]),
        ("CLÁUSULA TERCEIRA - DA MEDIÇÃO", [
            "3.1. Os serviços executados serão medidos mensalmente pelo engenheiro da obra, com a participação do encarregado da "
            "SUBEMPREITEIRA, no período de 26 (vinte e seis) do mês anterior a 25 (vinte e cinco) do mês de referência.",
            "3.2. Somente serão medidos serviços concluídos e aceitos pelo engenheiro, por pavimento ou trecho, conforme a memória "
            "de cálculo. Serviços refeitos por falha da SUBEMPREITEIRA não serão medidos novamente.",
            "3.3. Serviços não previstos no Anexo I somente serão executados e medidos mediante autorização escrita do engenheiro "
            "da obra, com preço previamente acordado."]),
        ("CLÁUSULA QUARTA - DO FATURAMENTO E DO PAGAMENTO", [
            "4.1. Aprovada a medição, a SUBEMPREITEIRA emitirá a NFS-e no valor medido, indicando a obra, o período e o número do "
            "Cadastro Nacional de Obras (CNO), e a enviará para financeiro@construtoraserradoipe.com.br.",
            "4.2. O pagamento será feito em até 10 (dez) dias úteis da emissão da NFS-e, por transferência PIX para conta de "
            "titularidade da SUBEMPREITEIRA, condicionado à entrega dos documentos da Cláusula Sétima.",
            "4.3. Notas fiscais emitidas em desacordo com a medição ou sem os destaques da Cláusula Quinta serão devolvidas."]),
        ("CLÁUSULA QUINTA - DAS RETENÇÕES", [
            "5.1. Por se tratar de cessão de mão de obra em obra de construção civil, a CONTRATANTE reterá 11% (onze por cento) do "
            "valor dos serviços, aplicados sobre a parcela de mão de obra, que as partes fixam em 70% (setenta por cento) do valor "
            "da nota, nos termos do art. 31 da Lei nº 8.212/1991, recolhendo o valor em nome da SUBEMPREITEIRA.",
            "5.2. A SUBEMPREITEIRA destacará na NFS-e a base de cálculo e o valor da retenção previdenciária. A falta do destaque "
            "não dispensa a retenção, que será feita pela CONTRATANTE no pagamento.",
            "5.3. A CONTRATANTE reterá também o ISSQN devido ao Município de Belo Horizonte, à alíquota de 3% (três por cento), na "
            "condição de substituta tributária."]),
        ("CLÁUSULA SEXTA - DOS PRAZOS", [
            "6.1. Os serviços serão executados conforme a programação semanal definida pelo mestre de obras e o cronograma da obra, "
            "obrigando-se a SUBEMPREITEIRA a manter efetivo suficiente para cumpri-los.",
            "6.2. O atraso injustificado de frente de serviço sujeitará a SUBEMPREITEIRA a multa de 0,5% (meio por cento) do valor "
            "da medição do mês por dia de atraso, limitada a 10% (dez por cento)."]),
        ("CLÁUSULA SÉTIMA - DAS OBRIGAÇÕES TRABALHISTAS E PREVIDENCIÁRIAS", [
            "7.1. A SUBEMPREITEIRA é a única empregadora do pessoal que utilizar, respondendo integralmente pelos salários, encargos, "
            "benefícios da convenção coletiva da construção civil de Belo Horizonte e eventuais condenações.",
            "7.2. Mensalmente, junto com a NFS-e, a SUBEMPREITEIRA entregará: folha de pagamento específica da obra; guias do FGTS "
            "Digital e da DCTFWeb quitadas, com o CNO da obra; relação de empregados alocados; fichas de entrega de EPI; ASO dos "
            "novos empregados.",
            "7.3. A falta de qualquer documento autoriza a CONTRATANTE a reter o pagamento até a regularização, sem multa ou juros."]),
        ("CLÁUSULA OITAVA - DA SEGURANÇA E SAÚDE NO TRABALHO (NR-18)", [
            "8.1. A SUBEMPREITEIRA cumprirá as Normas Regulamentadoras, em especial a NR-18, a NR-35 (trabalho em altura), a NR-10 "
            "(serviços em eletricidade, quando aplicável) e a NR-6 (EPI), e o Programa de Gerenciamento de Riscos (PGR) da obra.",
            "8.2. Todos os empregados participarão do treinamento admissional de 6 (seis) horas e do Diálogo Diário de Segurança, "
            "e só acessarão o canteiro com crachá, capacete, calçado de segurança e demais EPI exigidos para a atividade.",
            "8.3. Trabalhos em altura acima de 2 (dois) metros exigem cinto tipo paraquedista ancorado em linha de vida e "
            "permissão de trabalho emitida pelo técnico de segurança da obra.",
            "8.4. A CONTRATANTE poderá paralisar imediatamente qualquer atividade realizada em condição de risco grave e iminente, "
            "sem que isso gere direito a indenização, e afastar empregado que descumpra as normas de segurança.",
            "8.5. Acidentes de trabalho serão comunicados ao engenheiro da obra no mesmo dia, cabendo à SUBEMPREITEIRA emitir a CAT."]),
        ("CLÁUSULA NONA - DOS SEGUROS E DAS RESPONSABILIDADES", [
            "9.1. A SUBEMPREITEIRA manterá seguro de acidentes pessoais coletivo para seus empregados e responderá por danos "
            "causados à CONTRATANTE, aos clientes desta ou a terceiros por seus empregados ou prepostos.",
            "9.2. A SUBEMPREITEIRA responderá pela guarda e conservação dos materiais e equipamentos que receber, indenizando "
            "perdas acima do índice de quebra técnica de 3% (três por cento).",
            "9.3. A SUBEMPREITEIRA garante os serviços executados por 5 (cinco) anos quanto à solidez e segurança e por 1 (um) ano "
            "quanto a vícios aparentes, obrigando-se a corrigi-los em até 15 (quinze) dias da notificação."]),
        ("CLÁUSULA DÉCIMA - DOS RESÍDUOS E DO MEIO AMBIENTE", [
            "10.1. A SUBEMPREITEIRA segregará os resíduos gerados conforme o Plano de Gerenciamento de Resíduos da obra, "
            "depositando-os nas baias e caçambas indicadas pelo mestre de obras."]),
        ("CLÁUSULA DÉCIMA PRIMEIRA - DA VIGÊNCIA E DA RESCISÃO", [
            "11.1. Este contrato vigora por prazo indeterminado, vinculado às ordens de serviço emitidas pela CONTRATANTE.",
            "11.2. Qualquer das partes poderá rescindi-lo mediante aviso prévio escrito de 15 (quinze) dias, pagando-se os serviços "
            "executados e medidos até a data da rescisão.",
            "11.3. A rescisão será imediata, sem aviso prévio, em caso de descumprimento das Cláusulas Sétima ou Oitava, abandono "
            "de frente de serviço por mais de 3 (três) dias úteis ou subcontratação não autorizada."]),
        ("CLÁUSULA DÉCIMA SEGUNDA - DISPOSIÇÕES GERAIS E FORO", [
            "12.1. Este contrato não gera vínculo empregatício entre a CONTRATANTE e os empregados da SUBEMPREITEIRA.",
            "12.2. As partes tratarão os dados pessoais recebidos em razão deste contrato conforme a Lei nº 13.709/2018 (LGPD).",
            "12.3. Fica eleito o foro da Comarca de Belo Horizonte/MG.",
            "E por estarem justas e contratadas, as partes assinam o presente em 2 (duas) vias de igual teor, com 2 (duas) testemunhas."]),
    ]
    for title, paras in cl:
        st.append(D.P(title, "h3", S))
        for p_ in paras:
            st.append(D.P(p_, "j", S))
    st.append(Spacer(1, 4 * mm))
    st.append(D.P(f"Belo Horizonte, {fecha_longa(dd(d))}.", "n", S))
    st.append(Spacer(1, 8 * mm))
    st.append(KeepTogether(D.table(
        [[D.Signature(("sc", fcode, 1)), D.Signature(("sc", fcode, 2))],
         ["_____________________________", "_____________________________"],
         [f"{RAZAO}\nEduardo Martins - Diretor de engenharia", f"{f['razao_social']}\n{f['contato']}"],
         ["", ""],
         [D.Signature(("sc", fcode, 3), w=35 * mm), D.Signature(("sc", fcode, 4), w=35 * mm)],
         ["Testemunha: Beatriz Araújo", "Testemunha: Patrícia Lima"]],
        [85 * mm, 85 * mm], header=False, font_size=8.5, S=S, grid=False)))
    st.append(PageBreak())
    st.append(D.P("ANEXO I - TABELA DE PREÇOS UNITÁRIOS", "h2", S))
    rows_ = [["Obra", "Serviço", "Un.", "Preço unit. (R$)"]]
    for o, its, share in SUB_SCOPE[fcode]:
        for it in its:
            b_ = next((x for x in BUDGET[o] if x["item"] == it), None)
            if not b_:
                continue
            pu = (money(b_["preco_unitario"]) * Decimal(share)).quantize(Decimal("0.01"))
            desc = b_["descricao"].replace("Acréscimo: ", "").replace("Serviço extra: ", "")
            rows_.append([OBRAS[o]["nome"], desc + (" (mão de obra)" if fcode == "F19" else ""), b_["unidade"], D.num(pu)])
    st.append(D.table(rows_, [42 * mm, 95 * mm, 12 * mm, 26 * mm], right=(3,), font_size=7.8, S=S))
    st.append(Spacer(1, 4 * mm))
    st.append(D.P("Itens medidos por verba (vb) ou por mês são pagos pelo percentual executado no período.", "s", S))
    st.append(D.P("ANEXO II - DOCUMENTOS PARA ACESSO E PAGAMENTO", "h2", S))
    for t in ["Contrato social e cartão CNPJ", "Certidões negativas de débitos federais, estaduais, municipais, FGTS e trabalhistas",
              "PGR e PCMSO da empresa", "Relação de empregados com função, CPF e ASO", "Ficha de registro e comprovante do eSocial de cada empregado",
              "Certificados de treinamento NR-18 e NR-35 (e NR-10 para eletricistas)", "Apólice de seguro de acidentes pessoais coletivo",
              "Mensalmente: folha da obra, guias FGTS Digital e DCTFWeb com o CNO, fichas de EPI"]:
        st.append(D.P("• " + t, "n", S))
    path = DRIVE("Contratos de empreitada", "Subempreiteiros", f"Contrato subempreitada - {f['nome_fantasia']}.pdf")
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        D.build_pdf(clean, st, title="", on_page=on_page_factory(f"Contrato de subempreitada {num}"), margins=(22, 20, 28, 20),
                    page_numbers="Página {p} de {n}")
        D.scan(clean, path, ("subct", fcode), when=dd(d))
    return path


def run():
    docs = []
    obras = list(OBRAS.values())
    adits = ADIT
    subs = ["F12", "F13", "F14", "F15", "F16", "F19"]
    termos = True
    if Out.sample:
        obras = [OBRAS["OB-202"]]
        adits = [a for a in ADIT if a["id"] == "AD-201-03"]
        subs = ["F15"]
        termos = False
    for o in obras:
        for p in build_contract(o):
            docs.append({"tipo": "contrato", "ref": o["contrato"], "path": p})
    for a in adits:
        docs.append({"tipo": "aditivo", "ref": a["id"], "path": build_aditivo(a)})
    if termos:
        for p in build_termos():
            docs.append({"tipo": "termo_recebimento", "ref": "CT-2024-007", "path": p})
    for s in subs:
        docs.append({"tipo": "subempreitada", "ref": s, "path": build_sub(s)})
    return docs
