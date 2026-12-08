"""Boletins de medição (BM) sent to the clients, their memória de cálculo, the signed copies, and the internal
measurements of the subcontractors. Everything comes from medicoes.csv / medicoes_itens.csv / nfse_recebidas.csv."""
import os
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, KeepTogether

from .base import (D, Out, DRIVE, MED, MED_BY, MEDI, BUDGET, OBRAS, CLI, CLIENT_PEOPLE, NFSE_BY_BM, NFSE_REC, FORN, INCC,
                   R, dd, dec, money, brl, fd, qtd, MESES, MESES_AB, P, ZERO, obra_short, item_of)
from .letterhead import on_page_factory

OBRA_DIR = {"OB-201": "Pampulha - Mirante", "OB-202": "Savassi Corporate", "OB-203": "Vita Mater (reforma)",
            "OB-198": "Alto Buritis"}
ENG = {"OB-201": "si05", "OB-198": "si05", "OB-202": "si07", "OB-203": "si07"}
CREA = {"si05": "CREA-MG 118.442/D", "si07": "CREA-MG 131.907/D", "x02": "CREA-MG 245.118/D", "si04": "CREA-MG 86.215/D"}
ISS = Decimal("0.03")


def bm_names(m):
    oid, n = m["obra"], int(m["numero"])
    y, mo = int(m["mes"][:4]), int(m["mes"][5:])
    ab = MESES_AB[mo - 1]
    folder = DRIVE("Medições", OBRA_DIR[oid])
    names = {
        "OB-201": (f"Boletim de medição {n} Mirante Pampulha.pdf", f"Memoria de calculo BM{n} Pampulha.xlsx", f"BM{n} assinado fiscal.pdf"),
        "OB-202": (f"BM-{n:02d} SAVASSI CORPORATE ({ab}-{y % 100}).pdf", f"MC BM-{n:02d} Savassi.xlsx", None),
        "OB-203": (f"Medicao {n:02d} Vita Mater.pdf", f"Medicao {n:02d} Vita Mater - memoria.xlsx", None),
        "OB-198": (f"BM {n} Alto Buritis.pdf", f"BM {n} Alto Buritis - memória de cálculo.xlsx", f"BM {n} Alto Buritis - aprovado.pdf"),
    }[oid]
    return [os.path.join(folder, x) if x else None for x in names]


def lines_of(m):
    """Items of the boletim, in budget order, with the etapa."""
    oid = m["obra"]
    order = {b["item"]: k for k, b in enumerate(BUDGET[oid])}
    out = []
    for x in sorted(MEDI[m["bm"]], key=lambda r: order[r["item"]]):
        b = item_of(oid, x["item"])
        out.append(dict(x, etapa=b["etapa"], descricao=b["descricao"], unidade=b["unidade"], origem=b["origem"]))
    return out


def retencoes(m):
    o = OBRAS[m["obra"]]
    G = money(m["valor_bruto"])
    mat = (G * dec(o["materiais_pct"])).quantize(Decimal("0.01"), ROUND_HALF_UP)
    iss = ((G - mat) * ISS).quantize(Decimal("0.01"), ROUND_HALF_UP)
    inss = ((G * Decimal("0.55")).quantize(Decimal("0.01"), ROUND_HALF_UP) * Decimal("0.11")).quantize(Decimal("0.01"), ROUND_HALF_UP) \
        if o["inss_retencao_11"] == "true" else ZERO
    cauc = (G * Decimal("0.05")).quantize(Decimal("0.01"), ROUND_HALF_UP) if o["caucao_5pct"] == "true" else ZERO
    return G, mat, iss, inss, cauc, G - iss - inss - cauc


def story(m, signed=False):
    o = OBRAS[m["obra"]]
    c = CLI[o["cliente"]]
    n = int(m["numero"])
    y, mo = int(m["mes"][:4]), int(m["mes"][5:])
    S = D.styles(8)
    st = []
    st.append(D.P(f"BOLETIM DE MEDIÇÃO Nº {n:02d}", "h1", S))
    st.append(D.P(f"Medição mensal de serviços - {MESES[mo - 1].capitalize()}/{y}", "b", S))
    st.append(Spacer(1, 3 * mm))
    fac = dec(m["fator_aplicado"])
    head = [
        ("Obra", f"{o['nome']} - {o['endereco']}, Belo Horizonte/MG"), ("Contratante", f"{c['razao_social']} - CNPJ {c['cnpj']}"),
        ("Contrato", f"{o['contrato']} ({o['tipo_empreitada']}) - assinado em {fd(dd(o['assinatura']))}"),
        ("Período de medição", f"{fd(dd(m['periodo_ini']))} a {fd(dd(m['periodo_fim']))}"),
        ("Data-base do orçamento", f"{o['reajuste_incc_base'][5:]}/{o['reajuste_incc_base'][:4]}" if o["reajuste_incc_base"] else "05/2026 (sem reajuste)"),
        ("Emissão", fd(dd(m["data_emissao"]))),
    ]
    st.append(D.kv_table(head, [38 * mm, 225 * mm], font_size=8, S=S))
    st.append(Spacer(1, 3 * mm))
    hdr = ["Item", "Descrição do serviço", "Un.", "Qtd. contratada", "Preço unit. (R$)", "Acum. anterior", "No período",
           "Acumulado", "% acum.", "Valor no período (R$)", "Valor acumulado (R$)"]
    rows = [hdr]
    bold = []
    etapa = None
    for x in lines_of(m):
        if x["etapa"] != etapa:
            etapa = x["etapa"]
            rows.append(["", etapa.upper(), "", "", "", "", "", "", "", "", ""])
            bold.append(len(rows) - 1)
        un = x["unidade"]
        pu = money(x["preco_unitario"])
        vacc = (dec(x["qtd_acumulada"]) * pu).quantize(Decimal("0.01"), ROUND_HALF_UP)
        desc = x["descricao"]
        rows.append([x["item"], desc, un, qtd(x["qtd_contratada"], un), D.num(pu), qtd(x["qtd_anterior"], un),
                     qtd(x["qtd_periodo"], un), qtd(x["qtd_acumulada"], un), D.num(dec(x["pct_acumulado"])) + "%",
                     D.num(money(x["valor_periodo_pi"])), D.num(vacc)])
    vpi = money(m["valor_pi"])
    rows.append(["", "TOTAL DO PERÍODO A PREÇOS INICIAIS", "", "", "", "", "", "", "", D.num(vpi), ""])
    bold.append(len(rows) - 1)
    w = [12, 86, 9, 20, 19, 19, 18, 19, 13, 23, 25]
    st.append(D.table(rows, [x * mm for x in w], right=(3, 4, 5, 6, 7, 8, 9, 10), font_size=6.6, S=S, bold_rows=bold, zebra=False))
    st.append(Spacer(1, 4 * mm))
    G, mat, iss, inss, cauc, liq = retencoes(m)
    summ = [["Resumo financeiro", "R$"],
            ["Valor do período a preços iniciais (PI)", D.num(vpi)]]
    if o["reajuste_incc_base"]:
        by, bmn = o["reajuste_incc_base"][:4], o["reajuste_incc_base"][5:]
        if fac != 1:
            k = (int(m["mes"][:4]) * 12 + int(m["mes"][5:]) - int(by) * 12 - int(bmn) - 1) // 12
            ay, am = int(by) + k, int(bmn)
            i1 = INCC[f"{ay}-{am:02d}"]
            summ.append([f"Reajuste INCC-DI: I0 ({bmn}/{by}) = {D.num(INCC[o['reajuste_incc_base']], 3)}; "
                         f"I ({am:02d}/{ay}) = {D.num(i1, 3)}; fator {D.num(fac, 6)}", D.num(money(m["reajuste"]))])
        else:
            summ.append(["Reajuste INCC-DI", D.num(money(m["reajuste"]))])
    summ += [["VALOR BRUTO DA MEDIÇÃO", D.num(G)],
             ["Valor acumulado anterior (reajustado)", D.num(money(m["acumulado_anterior"]))],
             ["Valor acumulado até esta medição", D.num(money(m["acumulado"]))],
             ["Valor do contrato com aditivos (PI)", D.num(money(m["contrato_atual"]))],
             ["Avanço físico-financeiro acumulado (PI)", D.num(dec(m["pct_fisico"])) + "%"],
             ["Retenções previstas", ""],
             [f"ISSQN 3% (base: bruto menos {D.num(dec(o['materiais_pct']) * 100, 0)}% de materiais)", D.num(iss)]]
    if inss:
        summ.append(["INSS 11% sobre mão de obra (55% do bruto, cláusula 6.4)", D.num(inss)])
    if cauc:
        summ.append(["Caução contratual 5%", D.num(cauc)])
    summ.append(["VALOR LÍQUIDO PREVISTO", D.num(liq)])
    t = D.table(summ, [120 * mm, 35 * mm], right=(1,), font_size=7.5, S=S, bold_rows=(0, 3, len(summ) - 1))
    eng = P(ENG[m["obra"]])
    fis = CLIENT_PEOPLE[o["cliente"]][0]
    sig = [["Elaborado por", "Conferido por", "Responsável técnico", "Fiscalização da contratante"],
           [f"{P('x09')['name']}\nTécnica de medições", f"{P('si10')['name']}\nCoordenadora de medições",
            f"{eng['name']}\n{CREA[ENG[m['obra']]]}", f"{fis['name']}\n{fis['role']}"]]
    if signed:
        sig.append([D.Signature(("bm", m["bm"], 1), w=36 * mm, h_=10 * mm), D.Signature(("bm", m["bm"], 2), w=36 * mm, h_=10 * mm),
                    D.Signature(("bm", m["bm"], 3), w=36 * mm, h_=10 * mm), D.Signature(("bm", m["bm"], 4), w=36 * mm, h_=10 * mm)])
        sig.append(["", "", "", f"De acordo em {fd(dd(m['data_aprovacao']))}"])
    else:
        sig.append(["", "", "", "De acordo: ____/____/______"])
    st.append(KeepTogether([t, Spacer(1, 6 * mm), D.table(sig, [62 * mm] * 4, header=True, font_size=7, S=S, grid=False)]))
    return st


def build_bm(m):
    pdf, xls, signed = bm_names(m)
    D.build_pdf(pdf, story(m), title=f"Boletim de Medição {m['numero']} - {OBRAS[m['obra']]['nome']}", author="Aline Carvalho",
                creator="Microsoft Excel", on_page=on_page_factory(f"BM {int(m['numero']):02d} - {OBRAS[m['obra']]['nome']}", land=True),
                pagesize=landscape(A4), margins=(15, 15, 26, 16), page_numbers="Página {p} de {n}")
    memoria(m, xls)
    out = [pdf, xls]
    if signed and m["data_aprovacao"] and dd(m["data_aprovacao"]) <= dd("2026-11-30"):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            clean = os.path.join(td, "s.pdf")
            D.build_pdf(clean, story(m, signed=True), title="", author="", on_page=on_page_factory("", land=True),
                        pagesize=landscape(A4), margins=(15, 15, 26, 16), page_numbers="Página {p} de {n}")
            D.scan(clean, signed, ("bmscan", m["bm"]), when=dd(m["data_aprovacao"]))
        out.append(signed)
    return out


LOCAIS = ["Subsolos", "Térreo e áreas comuns", "Pavimentos 1 a 4", "Pavimentos 5 a 8", "Pavimentos 9 a 12", "Pavimentos 13 a 16",
          "Cobertura", "Fachada norte", "Fachada sul", "Fachadas leste/oeste", "Barrilete e reservatórios", "Garagem"]


def memoria(m, path):
    oid = m["obra"]
    r = R("memoria", m["bm"])
    rows_m = [["Item", "Descrição", "Local / trecho", "Un.", "Quantidade", "Observação"]]
    for x in lines_of(m):
        q = dec(x["qtd_periodo"])
        if q == 0:
            continue
        un = x["unidade"]
        locs = [l for l in x["locais"].split("|") if l] if x["locais"] else []
        if locs:
            per = (q / len(locs)).quantize(Decimal("0.01"), ROUND_HALF_UP)
            for k, l in enumerate(locs):
                v = per if k < len(locs) - 1 else q - per * (len(locs) - 1)
                rows_m.append([x["item"], x["descricao"], l, un, v, "Levantamento por pavimento (projeto executivo)"])
        elif un in ("mês", "vb") or oid == "OB-203":
            obs = "Medição proporcional ao prazo" if un == "mês" else ("Percentual executado do serviço" if un == "vb" else "Levantamento em campo")
            loc = "Obra" if un in ("mês", "vb") else r.choice(["1º pavimento", "2º pavimento", "3º pavimento", "4º pavimento", "Térreo"])
            rows_m.append([x["item"], x["descricao"], loc, un, q, obs])
        else:
            k = r.randint(1, 3)
            locs = r.sample(LOCAIS[:7] if oid != "OB-202" else LOCAIS[:6] + LOCAIS[7:10], k)
            acc = Decimal("0")
            for j, l in enumerate(locs):
                if j < k - 1:
                    v = (q * Decimal(str(r.uniform(0.25, 0.5)))).quantize(Decimal("1" if un in ("un", "pto", "cj") else "0.01"))
                    v = min(v, q - acc)
                else:
                    v = q - acc
                acc += v
                rows_m.append([x["item"], x["descricao"], l, un, v, "Levantamento em campo"])
    G, mat, iss, inss, cauc, liq = retencoes(m)
    res = [["Boletim", f"BM {int(m['numero']):02d}"], ["Obra", OBRAS[oid]["nome"]], ["Período", f"{fd(dd(m['periodo_ini']))} a {fd(dd(m['periodo_fim']))}"],
           ["Valor PI do período", money(m["valor_pi"])], ["Fator de reajuste aplicado", dec(m["fator_aplicado"])],
           ["Reajuste", money(m["reajuste"])], ["Valor bruto", G], ["ISS 3%", iss], ["INSS 11%", inss], ["Caução 5%", cauc],
           ["Líquido previsto", liq], ["Acumulado", money(m["acumulado"])], ["% físico acumulado", dec(m["pct_fisico"])]]
    acc = [["Item", "Descrição", "Un.", "Qtd. contratada", "Preço unit.", "Acum. anterior", "Período", "Acumulado", "% acum.", "Valor período (PI)"]]
    for x in lines_of(m):
        acc.append([x["item"], x["descricao"], x["unidade"], dec(x["qtd_contratada"]), money(x["preco_unitario"]),
                    dec(x["qtd_anterior"]), dec(x["qtd_periodo"]), dec(x["qtd_acumulada"]), dec(x["pct_acumulado"]),
                    money(x["valor_periodo_pi"])])
    D.xlsx(path, [{"name": "Resumo", "rows": res, "bold_rows": [], "freeze": False, "widths": {"A": 32, "B": 40}},
                  {"name": "Planilha", "rows": acc, "widths": {"B": 70}, "formats": {3: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "0.00"}},
                  {"name": "Memória de cálculo", "rows": rows_m, "widths": {"B": 60, "C": 26, "F": 40}, "formats": {4: "#,##0.00"}}],
           creator="Priscila Duarte", when=dd(m["data_emissao"]))


# ------------------------------------------------------------------ subcontractors (internal measurement sheets)
def sub_path(s):
    f = FORN[s["fornecedor"]]
    y, mo = int(s["competencia"][:4]), int(s["competencia"][5:])
    return DRIVE("Medições", OBRA_DIR[s["obra"]], "Empreiteiros",
                 f"Medição empreiteiro - {f['nome_fantasia']} - {MESES_AB[mo - 1]}-{y % 100}.pdf")


def build_sub(s):
    f = FORN[s["fornecedor"]]
    o = OBRAS[s["obra"]]
    y, mo = int(s["competencia"][:4]), int(s["competencia"][5:])
    S = D.styles(8.5)
    val = money(s["valor_servicos"])
    base = money(s["base_inss"])
    inss = money(s["inss_devido"])
    iss = money(s["iss_retido"])
    st = [D.P("MEDIÇÃO DE SERVIÇOS DE EMPREITEIRO", "h1", S),
          D.kv_table([("Empreiteiro", f"{f['razao_social']} - CNPJ {f['cnpj']}"), ("Obra", o["nome"]),
                      ("Competência", f"{MESES[mo - 1]}/{y}"), ("Contrato", f"Subempreitada {f['code'][1:]}/{o['id'][3:]} - preços unitários")],
                     [35 * mm, 140 * mm], font_size=8.5, S=S),
          Spacer(1, 4 * mm)]
    from .base import MEDI as _M
    items = []
    bm = next((m for m in MED if m["obra"] == s["obra"] and m["mes"] == s["competencia"]), None)
    scope = {"F12": "Drywall, forros e shafts", "F13": "Instalações elétricas", "F14": "Instalações hidrossanitárias",
             "F15": "Pintura", "F16": "Impermeabilização", "F19": "Mão de obra: armação, fôrmas, alvenaria, reboco e contrapiso"}[f["code"]]
    rows = [["Serviço", "Referência", "Valor (R$)"], [scope, f"Conforme avanço do mês na obra ({bm['bm'] if bm else ''})", D.num(val)],
            ["TOTAL DA MEDIÇÃO", "", D.num(val)]]
    st.append(D.table(rows, [80 * mm, 65 * mm, 30 * mm], right=(2,), font_size=8.5, S=S, bold_rows=(len(rows) - 1,)))
    st.append(Spacer(1, 4 * mm))
    rt = [["Retenções na nota fiscal do empreiteiro", "R$"], ["INSS 11% sobre mão de obra (70% do valor)", D.num(inss)],
          ["ISSQN 3% retido pela Serra do Ipê", D.num(iss)], ["Valor líquido a pagar", D.num(val - inss - iss)]]
    st.append(D.table(rt, [120 * mm, 30 * mm], right=(1,), font_size=8.5, S=S, bold_rows=(3,)))
    st.append(Spacer(1, 10 * mm))
    eng = P(ENG[s["obra"]])
    st.append(D.table([["Engenheiro da obra", "Empreiteiro"], [eng["name"], f["contato"]],
                       [D.Signature(("sub", s["chave"], 1), w=40 * mm), D.Signature(("sub", s["chave"], 2), w=40 * mm)]],
                      [85 * mm, 85 * mm], font_size=8, S=S, grid=False))
    path = sub_path(s)
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        clean = os.path.join(td, "c.pdf")
        D.build_pdf(clean, st, title="", author=eng["name"], on_page=on_page_factory("Medição de empreiteiro"),
                    margins=(18, 18, 28, 18))
        D.scan(clean, path, ("subscan", s["chave"]), when=dd(s["data_emissao"]))
    return path


def run():
    docs = []
    meds = [m for m in MED if m["no_periodo"] == "true"]
    subs = NFSE_REC
    if Out.sample:
        meds = [m for m in meds if m["bm"] in ("BM-202-13", "BM-201-19")]
        subs = [s for s in subs if s["fornecedor"] == "F15" and s["obra"] == "OB-202"][:1]
    for m in meds:
        for p in build_bm(m):
            docs.append({"bm": m["bm"], "path": p})
    for s in subs:
        docs.append({"bm": "", "nfse_recebida": s["numero"], "path": build_sub(s)})
    return docs
