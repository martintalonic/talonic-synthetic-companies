"""Gmail: four mailboxes exported with Google Takeout (pt-BR) as .mbox.

financeiro@ (Juliana Rocha, Diego Nascimento): supplier NF-e and subcontractor NFS-e, NFS-e sent to clients, payment
advices, rental invoices, the cancelled NF-e. compras@ (Patrícia Lima, Tatiane Freitas): purchase orders sent from
Sienge, supplier confirmations, quotes, the wrong delivery and the emergency purchase. medicoes@ (Aline Carvalho,
Priscila Duarte): boletins sent and approved, the glosa, the addenda. fernanda.costa@: collections, the Buritis caução,
the bank, the accountant, payroll totals and the result per site (Finance only). About 10% noise in each mailbox.
Attachments are the same bytes as the files elsewhere in DATOS when the file exists there."""
import datetime as dt
import os
import tempfile
from collections import defaultdict
from decimal import Decimal

from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from . import nfe as NF
from . import nfse as NS
from . import medicoes as ME
from .base import (D, Out, GMAIL, TZ, NFE, NFSE, NFSE_REC, MED, MED_BY, PEDIDOS, PC, PCI, FORN, CLI, CLIENT_PEOPLE, OBRAS,
                   RECEB, ADIT, CP, IMPOSTOS, RES, P, R, dd, money, brl, fd, MESES, MESES_AB, DOMAIN, FIN, COMPRAS, MEDICOES,
                   firma, P0, P1, obra_short, digits, ascii_up, rows, CNPJ, DRIVE, PMONTHS)
from .letterhead import on_page_factory
from comun import add_months

FER = P("si02")["email"]
BOXES = {"financeiro": FIN, "compras": COMPRAS, "medicoes": MEDICOES, "fernanda": FER}
DIAS_AB = ["seg.", "ter.", "qua.", "qui.", "sex.", "sáb.", "dom."]
MON_AB = ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."]


def at(d, h, m=0, s=0):
    if isinstance(d, str):
        d = dd(d)
    return dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=TZ)


def quote_header(when, frm):
    return f"Em {DIAS_AB[when.weekday()]}, {when.day} de {MON_AB[when.month - 1]} de {when.year} às {when.strftime('%H:%M')}, {frm} escreveu:"


def quoted(prev):
    when, frm, body = prev
    return "\n\n" + quote_header(when, frm) + "\n" + "\n".join("> " + ln for ln in body.split("\n"))


class Store:
    def __init__(self):
        self.msgs = []  # dicts
        self.threads = defaultdict(list)

    def add(self, boxes, thread, when, frm, to, subject, body, cc=None, attach=(), kind="", ref="", labels=None, quote=True):
        prev = self.threads[thread][-1] if self.threads[thread] else None
        full = body
        if prev and quote:
            full = body + quoted((prev["when"], prev["frm"], prev["body_full"]))
        mid = D.msg_id((thread, when.isoformat(), frm), frm.split("@")[-1].strip(">"))
        refs = [m["mid"] for m in self.threads[thread]]
        m = {"boxes": boxes, "thread": thread, "when": when, "frm": frm, "to": to, "cc": cc, "subject": subject,
             "body_full": full, "attach": list(attach), "kind": kind, "ref": ref, "mid": mid,
             "in_reply_to": refs[-1] if refs else None, "refs": refs, "labels": labels or {}}
        self.threads[thread].append(m)
        self.msgs.append(m)
        return m


def addr(name, email):
    """Plain 'Name <email>': the email policy encodes non-ASCII names when the message is written."""
    return f"{name} <{email}>"


def me(pid, box=None):
    p = P(pid)
    return addr(p["name"], box or p["email"])


def file_or(path, builder):
    if path and os.path.exists(path):
        return open(path, "rb").read()
    return builder()


def cli(code, k):
    c = CLIENT_PEOPLE[code][k]
    return addr(c["name"], c["email"]), c


# ------------------------------------------------------------------ financeiro@
SUP_STYLE = {
    "F01": ("Faturamento Concreto Itatiaia", "faturamento@concretoitatiaia.com.br", "NF-e {n} - Concretagem obra {obra}", "erp"),
    "F02": ("Aço Barreiro - NF-e", "nfe@acobarreiro.com.br", "Nota Fiscal Eletrônica Nº {n9} - Ferro e Aço Barreiro", "erp"),
    "F03": ("Depósito Cabana", "nfe@depositocabana.com.br", "NFe {n} Deposito Cabana", "erp"),
    "F04": ("Edson Lacerda", "comercial@ceramicaparaopeba.com.br", "Nota {n} - Cerâmica Paraopeba", "person"),
    "F05": ("Eletro Fios Contorno", "nfe@eletrofioscontorno.com.br", "Envio de NF-e - Nº {n}", "erp"),
    "F06": ("Fabiana Torres", "vendas@hidrominas.com.br", "NF {n} Hidro Minas - Serra do Ipê", "person"),
    "F07": ("Serra Azul Revestimentos", "pedidos@serraazulrevestimentos.com.br", "Serra Azul - NF-e {n} - Pedido {pc}", "erp"),
    "F08": ("Financeiro Alumínio Horizonte", "financeiro@aluminiohorizonte.com.br", "NFe {n} Aluminio Horizonte", "person"),
    "F09": ("Tintas Gameleira", "nfe@tintasgameleira.com.br", "Documento fiscal eletrônico - NF-e {n}", "erp"),
    "F10": ("Leandro Bicalho", "vendas@impermaxminas.com.br", "NF {n} impermax", "person"),
    "F11": ("Josias Prado", "madeireirariodasvelhas@gmail.com", "nota fiscal madeira", "person"),
}


def nfe_mail(st, n):
    f = FORN[n["fornecedor"]]
    name, email, subj, style = SUP_STYLE[n["fornecedor"]]
    xp, pp = NF.paths(n)
    att = [(os.path.basename(xp), file_or(xp, lambda: NF.xml_bytes(n)), "application/xml")]
    if NF.has_pdf(n) and not NF.is_scan(n):
        att.append((os.path.basename(pp), file_or(pp, lambda: NF.pdf_bytes(n)), "application/pdf"))
    r = R("nfemail", n["chave"])
    d = dd(n["data_emissao"])
    when = at(d, *[NF.hora(n)[0], min(59, NF.hora(n)[1] + r.randint(3, 40))])
    obra = obra_short(n["obra_entrega"])
    s = subj.format(n=n["numero"], n9=f"{int(n['numero']):09d}", pc=n["pc"] or "-", obra=obra)
    if style == "erp":
        body = (f"Prezado cliente,\n\nSegue em anexo o arquivo XML da Nota Fiscal Eletrônica nº {n['numero']}, série {n['serie']}, "
                f"emitida por {f['razao_social']} (CNPJ {f['cnpj']}).\n\nChave de acesso: {n['chave']}\nValor total: {brl(n['valor_nf'])}\n\n"
                f"O boleto foi registrado e estará disponível no DDA do seu banco.\n\nEsta é uma mensagem automática, favor não responder.\n"
                f"{f['razao_social']}")
    else:
        body = r.choice([
            f"Boa tarde Juliana,\n\nsegue NF {n['numero']} referente ao pedido {n['pc'] or ''} entregue na obra {obra}.\nValor {brl(n['valor_nf'])}.\n\nAtt,\n{name}\n{f['nome_fantasia']}",
            f"Bom dia,\n\nEncaminho a nota {n['numero']} e o XML.\nQualquer dúvida estou à disposição.\n\n{name}\n{f['nome_fantasia']} | {f['email']}",
            f"Segue nf {n['numero']}\nboleto vai pelo banco\n\n{name}"])
    st.add(["financeiro"], ("nfe", n["chave"]), when, addr(name, email), FIN, s, body, attach=att, kind="nfe_recebida", ref=n["numero"])
    return when


def cancel_mail(st, n_c, n_new):
    f = FORN[n_c["fornecedor"]]
    ev = os.path.join(os.path.dirname(NF.paths(n_c)[0]), f"{n_c['chave']}-procEventoNFe-110111.xml")
    when = at(dd(n_c["data_emissao"]) + dt.timedelta(days=1), 10, 31)
    body = (f"Prezados,\n\nInformamos que a NF-e nº {n_c['numero']} foi CANCELADA por erro no endereço de entrega. Uma nova nota será "
            f"emitida em substituição.\nSegue o XML do evento de cancelamento.\n\nDesconsiderar o boleto anterior.\n\n"
            f"Cristiane Lobo\nTintas Gameleira - Faturamento")
    st.add(["financeiro"], ("cancel", n_c["chave"]), when, addr("Cristiane Lobo", "nfe@tintasgameleira.com.br"), FIN,
           f"CANCELAMENTO NF-e {n_c['numero']}", body,
           attach=[(os.path.basename(ev), file_or(ev, lambda: NF.cancel_event_xml(n_c, when.date()).encode()), "application/xml")],
           kind="nfe_cancelada", ref=n_c["numero"])


def nfse_rec_mail(st, s):
    f = FORN[s["fornecedor"]]
    xp, pp = NS.received_paths(s)
    d = dd(s["data_emissao"])
    r = R("nfsrecmail", s["chave"])
    when = at(d, r.randint(9, 18), r.randint(0, 59))
    att = [(os.path.basename(pp), file_or(pp, lambda: _danfse_bytes(NS.received(s))), "application/pdf"),
           (os.path.basename(xp), file_or(xp, lambda: NS.xml(NS.received(s)).encode()), "application/xml")]
    y, m = int(s["competencia"][:4]), int(s["competencia"][5:])
    body = r.choice([
        f"Boa tarde,\n\nsegue a nota fiscal de serviço nº {int(s['numero'])} referente à medição de {MESES[m - 1]} na obra {obra_short(s['obra'])}.\n\nAtenciosamente,\n{f['contato']}\n{f['razao_social']}",
        f"Juliana bom dia\nsegue nf {int(s['numero'])} medição {MESES_AB[m - 1]}/{y} {obra_short(s['obra'])}\nobrigado\n{f['contato']}"])
    st.add(["financeiro"], ("nfsrec", s["chave"]), when, addr(f["contato"], f["email"]), FIN,
           f"NFS-e {int(s['numero'])} - {f['nome_fantasia']} - medição {MESES_AB[m - 1]}/{y}", body, attach=att,
           kind="nfse_recebida", ref=s["numero"])


def _danfse_bytes(d):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        NS.danfse(p, d)
        return open(p, "rb").read()


def nfse_sent(st, n):
    o = OBRAS[n["obra"]]
    c = CLI[n["cliente"]]
    xp, pp = NS.issued_paths(n)
    att = [(os.path.basename(pp), file_or(pp, lambda: _danfse_bytes(NS.issued(n))), "application/pdf"),
           (os.path.basename(xp), file_or(xp, lambda: NS.xml(NS.issued(n)).encode()), "application/xml")]
    to, cp = cli(n["cliente"], -1)
    fis, _ = cli(n["cliente"], 0)
    d = dd(n["data_emissao"])
    r = R("nfsesent", n["numero"])
    when = at(d, r.randint(14, 17), r.randint(0, 59))
    m = MED_BY[n["bm"]]
    body = (f"Prezada(o) {cp['first']},\n\nSegue a NFS-e nº {n['numero']} referente à medição nº {int(m['numero']):02d} "
            f"({MESES[int(m['mes'][5:]) - 1]}/{m['mes'][:4]}) da obra {o['nome']}, aprovada pela fiscalização em {fd(dd(m['data_aprovacao']))}.\n\n"
            f"Valor bruto: {brl(n['valor_servicos'])}\n"
            + (f"ISS retido (3%): {brl(n['iss'])}\n" if n["iss_retido"] == "true" else "")
            + (f"INSS retido: {brl(n['inss_retido'])}\n" if money(n["inss_retido"]) else "")
            + (f"Caução contratual (5%): {brl(n['caucao'])}\n" if money(n["caucao"]) else "")
            + f"Valor líquido: {brl(n['valor_liquido'])}\nVencimento: {fd(dd(n['vencimento']))}\n\n"
            f"Dados para pagamento: Banco Inconfidência (739), ag. 0412-7, c/c 18233-5, PIX CNPJ {CNPJ}.\n\n"
            f"Atenciosamente,\n\n" + firma("si03", FIN))
    st.add(["financeiro"], ("nfsesent", n["numero"]), when, me("si03", FIN), to, f"NFS-e {n['numero']} - {o['nome']} - Medição {int(m['numero']):02d}",
           body, cc=[fis, addr("Medições Serra do Ipê", MEDICOES)], attach=att, kind="nfse_emitida", ref=n["numero"])


def receipts(st):
    for rc in RECEB:
        d = dd(rc["data"])
        if not (P0 <= d <= P1):
            continue
        r = R("rec", rc["id"])
        if rc["cliente"] == "C1" and rc["tipo"] == "medição":
            n = next(x for x in NFSE if x["numero"] == rc["nfse"])
            body = (f"Prezados,\n\nInformamos o pagamento abaixo, realizado nesta data por ORVALHO INCORPORAÇÕES LTDA. em nome de "
                    f"LAGOA SERENA EMPREENDIMENTOS IMOBILIÁRIOS SPE LTDA.\n\nDocumento: NFS-e {n['numero']}\nValor bruto: {brl(n['valor_servicos'])}\n"
                    f"(-) ISS retido: {brl(n['iss'])}\n(-) Caução 5%: {brl(n['caucao'])}\n"
                    + (f"(-) Glosa BM {int(MED_BY[n['bm']]['numero'])}: R$ 23.450,00\n" if rc["nota"].startswith("glosa") else "")
                    + f"Valor pago: {brl(rc['valor'])}\n\nAtenciosamente,\nSandra Pacheco\nContas a Pagar - Grupo Orvalho")
            st.add(["financeiro"], ("pay", rc["id"]), at(d, 16, r.randint(0, 59)), addr("Sandra Pacheco", "financeiro@grupoorvalho.com.br"),
                   FIN, f"Aviso de pagamento - Orvalho Incorporações - NF {n['numero']}", body, kind="aviso_pagamento", ref=rc["id"])
        elif rc["cliente"] == "C4" and rc["tipo"] != "medição":
            pass  # caução: in Fernanda's mailbox
        elif r.random() < 0.5:
            st.add(["financeiro"], ("pay", rc["id"]), at(d, 11, r.randint(0, 59)), "Banco Inconfidência <avisos@bancoinconfidencia.com.br>", FIN,
                   "Crédito em conta - TED recebida", f"Olá, CONSTRUTORA SERRA DO IPE LTDA.\n\nVocê recebeu uma transferência:\n"
                   f"Remetente: {rc['pagador_extrato']}\nValor: {brl(rc['valor'])}\nData: {fd(d)}\nConta: ag. 0412-7 c/c 18233-5\n\n"
                   f"Banco Inconfidência - Esta é uma mensagem automática.", kind="banco", ref=rc["id"])


def glosa_and_delay(st):
    n19 = next(n for n in NFSE if n["bm"] == "BM-201-19")
    to, cp = cli("C1", 0)
    w = at("2026-10-07", 9, 48)
    body = ("Aline, bom dia.\n\nNa vistoria de ontem constatei que a pintura (item 11.1) do 9º ao 12º pavimento não está concluída "
            "como foi medido no BM 19: falta a segunda demão em várias unidades. Vou glosar R$ 23.450,00 do pagamento da NF "
            f"{n19['numero']} e vocês medem de novo quando terminar.\n\nJá avisei o financeiro do grupo.\n\nAtt,\nMônica Andrade\n"
            "Engenheira fiscal - Lagoa Serena / Grupo Orvalho")
    st.add(["medicoes", "financeiro"], ("glosa", "19"), w, to, MEDICOES, "Glosa BM 19 - pintura", body,
           cc=[FIN, addr("Carlos Pereira", P("si05")["email"])], kind="glosa")
    st.add(["medicoes", "financeiro"], ("glosa", "19"), at("2026-10-07", 11, 15), me("si10", MEDICOES), to, "RE: Glosa BM 19 - pintura",
           "Mônica, recebido. Vou conferir com o Carlos.\n\nAline", cc=[FIN, P("si05")["email"]], kind="glosa")
    to2, _ = cli("C1", 2)
    st.add(["fernanda", "financeiro"], ("atraso", "out"), at("2026-10-27", 17, 2), addr("Heitor Campos", "heitor.campos@grupoorvalho.com.br"),
           FER, "Pagamento medição de outubro - Mirante Pampulha",
           "Fernanda, boa tarde.\n\nPeço sua compreensão: por um descasamento no repasse do financiamento à produção, vamos atrasar "
           "o pagamento da medição de outubro da Pampulha. A previsão é a segunda quinzena de dezembro. As demais seguem normais.\n\n"
           "Abraço,\nHeitor Campos\nDiretor de Incorporação - Grupo Orvalho", cc=[to2, FIN], kind="cobranca")
    st.add(["fernanda", "financeiro"], ("atraso", "out"), at("2026-10-28", 9, 20), me("si02"), "heitor.campos@grupoorvalho.com.br",
           "RE: Pagamento medição de outubro - Mirante Pampulha",
           "Heitor, bom dia.\n\nEntendido, mas preciso de uma data firme: a medição de novembro também vence em dezembro e temos "
           "a folha e os fornecedores. Consegue pelo menos metade em novembro?\n\nFernanda\n\n" + firma("si02"), cc=[FIN], kind="cobranca")
    n20 = next(n for n in NFSE if n["bm"] == "BM-201-20")
    st.add(["fernanda", "financeiro"], ("atraso", "out"), at("2026-11-25", 10, 5), me("si02"), "heitor.campos@grupoorvalho.com.br",
           f"RE: Pagamento medição de outubro - Mirante Pampulha",
           f"Heitor, a NF {n20['numero']} ({brl(n20['valor_liquido'])} líquido) venceu em {fd(dd(n20['vencimento']))} e segue em aberto. "
           "Aguardo retorno.\n\nFernanda", cc=[FIN], kind="cobranca")


def rentals(st):
    from .base import FORN_BY_CREDOR
    for c in CP:
        f = FORN_BY_CREDOR.get(c["credor"])
        if not f or f["code"] not in ("F17", "F20", "F21"):
            continue
        d = dd(c["data_emissao"])
        if d < P0:
            continue
        r = R("rent", c["titulo"])
        obra = obra_short(c["obra"]) if c["obra"] in OBRAS else "escritório"
        if f["code"] == "F17":
            subj = f"Fatura de locação {c['documento']} - {obra}"
            body = (f"Prezado cliente,\n\nSegue fatura de locação de bens móveis nº {c['documento'].split()[-1]} referente a "
                    f"{MESES[d.month - 1]}/{d.year} (obra {obra}): grua, andaimes e elevador de obra conforme contrato.\n"
                    f"Valor: {brl(c['valor_bruto'])} - vencimento {fd(dd(c['data_vencimento']))}.\n\n"
                    "Locação de bens móveis não está sujeita a ISS (Súmula Vinculante 31 do STF), por isso não há NFS-e.\n\n"
                    "Sílvia Amaral\nCobrança - Locaminas")
        else:
            subj = f"NFS-e {c['documento'].split()[-1]} - {f['nome_fantasia']}"
            body = f"Bom dia,\nsegue nota de {MESES[d.month - 1]} no valor de {brl(c['valor_bruto'])}, vencimento {fd(dd(c['data_vencimento']))}.\n\n{f['contato']}\n{f['nome_fantasia']}"
        st.add(["financeiro"], ("rent", c["titulo"]), at(d, r.randint(8, 12), r.randint(0, 59)), addr(f["contato"], f["email"]), FIN, subj, body,
               kind="fatura_servico", ref=c["titulo"])


# ------------------------------------------------------------------ compras@
def pc_pdf(p):
    f = FORN[p["fornecedor"]]
    o = OBRAS[p["obra"]]
    S = D.styles(8.5)
    st = [D.P(f"PEDIDO DE COMPRA Nº {p['pc']}", "h1", S),
          D.kv_table([("Fornecedor", f"{f['razao_social']} - CNPJ {f['cnpj']}"), ("Data", fd(dd(p["data"]))),
                      ("Obra / local de entrega", f"{o['nome']} - {o['endereco']}, Belo Horizonte/MG - CEP {o['cep']}"),
                      ("Previsão de entrega", fd(dd(p["previsao_entrega"]))), ("Condição de pagamento", p["condicao_pagamento"]),
                      ("Comprador(a)", p["comprador"]), ("Faturar para", f"Construtora Serra do Ipê Ltda. - CNPJ {CNPJ}")],
                     [45 * mm, 130 * mm], font_size=8.5, S=S), Spacer(1, 4 * mm)]
    rows_ = [["Item", "Insumo", "Descrição", "Un.", "Quantidade", "Preço unit. (R$)", "Total (R$)"]]
    for i in PCI[p["pc"]]:
        rows_.append([i["seq"], i["insumo"], i["descricao"], i["unidade"], D.num(Decimal(i["quantidade"])), D.num(money(i["preco_unitario"]), 4)
                      if Decimal(i["preco_unitario"]) < 10 else D.num(money(i["preco_unitario"])), D.num(money(i["total"]))])
    rows_.append(["", "", "TOTAL DO PEDIDO", "", "", "", D.num(money(p["valor_total"]))])
    st.append(D.table(rows_, [10 * mm, 14 * mm, 76 * mm, 10 * mm, 20 * mm, 22 * mm, 24 * mm], right=(4, 5, 6), font_size=7.5, S=S,
                      bold_rows=(len(rows_) - 1,)))
    st.append(Spacer(1, 4 * mm))
    st.append(D.P("Observações: informar o número deste pedido na nota fiscal (campo xPed). Entregas somente de segunda a sexta, "
                  "das 7h às 16h, com agendamento com o almoxarifado da obra. Notas com preço divergente do pedido serão devolvidas.", "s", S))
    return D.pdf_bytes(st, title=f"Pedido {p['pc']}", author="Sienge", creator="Sienge", on_page=on_page_factory("Pedido de compra"),
                       margins=(18, 18, 28, 18))


def pc_mails(st, lst=None):
    for p in (lst if lst is not None else PEDIDOS):
        f = FORN[p["fornecedor"]]
        d = dd(p["data"])
        r = R("pcmail", p["pc"])
        buyer = "x06" if p["comprador"].startswith("Tat") else "si08"
        when = at(d, r.randint(9, 16), r.randint(0, 59))
        body = (f"Bom dia {f['contato'].split()[0]},\n\nSegue em anexo o pedido de compra nº {p['pc']} para entrega na obra "
                f"{OBRAS[p['obra']]['nome']} ({OBRAS[p['obra']]['endereco']}), previsão {fd(dd(p['previsao_entrega']))}.\n\n"
                f"Favor confirmar o recebimento e informar o número do pedido na nota fiscal.\n\nObrigada,\n\n" + firma(buyer, COMPRAS))
        st.add(["compras"], ("pc", p["pc"]), when, me(buyer, COMPRAS), addr(f["contato"], f["email"]),
               f"Pedido de compra {p['pc']} - Serra do Ipê - obra {obra_short(p['obra'])}", body,
               attach=[(f"Pedido_{p['pc']}.pdf", pc_pdf(p), "application/pdf")], kind="pedido", ref=p["pc"])
        if r.random() < 0.45:
            st.add(["compras"], ("pc", p["pc"]), when + dt.timedelta(hours=r.randint(1, 20)), addr(f["contato"], f["email"]), COMPRAS,
                   f"RE: Pedido de compra {p['pc']} - Serra do Ipê - obra {obra_short(p['obra'])}",
                   r.choice([f"Recebido. Entrega confirmada para {fd(dd(p['previsao_entrega']))}.\n\n{f['contato']}",
                             "Pedido recebido, obrigado!", f"Confirmado. Programamos a entrega.\n\nAtt\n{f['contato']}\n{f['nome_fantasia']}"]),
                   kind="pedido", ref=p["pc"])
        if r.random() < 0.18:
            # quote request before the order
            q = when - dt.timedelta(days=r.randint(2, 5))
            st.add(["compras"], ("cot", p["pc"]), q, me(buyer, COMPRAS), addr(f["contato"], f["email"]),
                   f"Cotação - {', '.join(i['descricao'].split()[0].lower() for i in PCI[p['pc']][:2])} - obra {obra_short(p['obra'])}",
                   "Bom dia,\n\nPor favor, cotar os itens abaixo com prazo de entrega e condição de pagamento:\n"
                   + "\n".join(f"- {i['descricao']}: {D.num(Decimal(i['quantidade']))} {i['unidade']}" for i in PCI[p["pc"]])
                   + "\n\nObrigada,\n" + P(buyer)["name"], kind="cotacao", ref=p["pc"])
            st.add(["compras"], ("cot", p["pc"]), q + dt.timedelta(hours=r.randint(3, 30)), addr(f["contato"], f["email"]), COMPRAS,
                   "RE: Cotação", f"Segue: valores conforme tabela vigente, entrega em {r.randint(2, 6)} dias úteis.\n\n{f['contato']}",
                   kind="cotacao", ref=p["pc"])


def compras_special(st):
    wrong = next(n for n in NFE if n["trap"] == "obra_errada")
    f = FORN["F04"]
    st.add(["compras"], ("wrong", "1"), at(wrong["data_emissao"], 11, 10), me("si08", COMPRAS), addr(f["contato"], f["email"]),
           f"Entrega pedido {wrong['pc']} - endereço errado",
           f"Edson, bom dia.\n\nO pedido {wrong['pc']} era para a obra Mirante Pampulha (Rua Ministro Guimarães, 915), mas a NF {wrong['numero']} "
           f"saiu com entrega no Savassi Corporate e o caminhão descarregou lá. Vou providenciar a transferência entre as obras, mas "
           "preciso que vocês corrijam o cadastro de entrega para os próximos pedidos.\n\n" + firma("si08", COMPRAS), kind="divergencia")
    st.add(["compras"], ("wrong", "1"), at(wrong["data_emissao"], 15, 42), addr(f["contato"], f["email"]), COMPRAS,
           f"RE: Entrega pedido {wrong['pc']} - endereço errado",
           "Patrícia, desculpa. O vendedor puxou o endereço do último pedido. Já corrigimos o cadastro.\n\nEdson Lacerda\nCerâmica Paraopeba",
           kind="divergencia")
    st.add(["compras"], ("serraazul", "tab"), at("2026-09-28", 9, 2), addr("Bruno Melgaço", "pedidos@serraazulrevestimentos.com.br"), COMPRAS,
           "Nova tabela de preços - outubro/2026", "Prezados clientes,\n\nInformamos que a partir de 01/10/2026 entra em vigor a nova tabela "
           "de preços da Serra Azul Revestimentos, com reajuste médio de 7,2% nas linhas de porcelanato. Pedidos já confirmados serão "
           "faturados pela nova tabela a partir dessa data.\n\nBruno Melgaço\nSerra Azul Revestimentos", kind="fornecedor")
    st.add(["compras"], ("serraazul", "tab"), at("2026-09-28", 10, 40), me("si08", COMPRAS), "pedidos@serraazulrevestimentos.com.br",
           "RE: Nova tabela de preços - outubro/2026", "Bruno,\n\nNossos pedidos de outubro já estão negociados na tabela de setembro "
           "(acordo de fornecimento da Pampulha). Não aceitamos faturamento na tabela nova para esses pedidos.\n\nPatrícia", kind="fornecedor")
    st.add(["compras"], ("imper", "emerg"), at("2026-09-09", 18, 20), me("si08", COMPRAS), "vendas@impermaxminas.com.br",
           "Compra urgente manta 4mm - obra Pampulha", "Leandro,\n\nconforme falamos por telefone: 36 rolos de manta asfáltica 4mm tipo III, "
           "entrega amanhã até 8h na obra Mirante Pampulha (Rua Ministro Guimarães, 915). Preço combinado R$ 298,00 o rolo. "
           "O pedido no sistema eu mando depois.\n\nPatrícia", kind="urgente")
    st.add(["compras"], ("imper", "emerg"), at("2026-09-09", 18, 51), addr("Leandro Bicalho", "vendas@impermaxminas.com.br"), COMPRAS,
           "RE: Compra urgente manta 4mm - obra Pampulha", "Patrícia, combinado. Sai amanhã 6h30.\n\nLeandro", kind="urgente")


# ------------------------------------------------------------------ medicoes@
def bm_mails(st):
    for m in MED:
        if m["no_periodo"] != "true":
            continue
        o = OBRAS[m["obra"]]
        pdfp, xlsp, _ = ME.bm_names(m)
        att = [(os.path.basename(pdfp), file_or(pdfp, lambda: _bm_bytes(m)), "application/pdf")]
        if os.path.exists(xlsp):
            att.append((os.path.basename(xlsp), open(xlsp, "rb").read(),
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"))
        to, cp = cli(o["cliente"], 0)
        em = dd(m["data_emissao"])
        r = R("bmmail", m["bm"])
        n = int(m["numero"])
        when = at(em, 16, r.randint(0, 59))
        eng = "si05" if m["obra"] in ("OB-201", "OB-198") else "si07"
        body = (f"Prezado(a) {cp['first']},\n\nSegue o Boletim de Medição nº {n:02d} da obra {o['nome']}, referente ao período de "
                f"{fd(dd(m['periodo_ini']))} a {fd(dd(m['periodo_fim']))}, com a memória de cálculo.\n\n"
                f"Valor bruto da medição: {brl(m['valor_bruto'])}\nAvanço físico-financeiro acumulado: {D.num(Decimal(m['pct_fisico']))}%\n\n"
                "Ficamos no aguardo da aprovação para emissão da nota fiscal.\n\nAtenciosamente,\n\n" + firma("si10", MEDICOES))
        st.add(["medicoes"], ("bm", m["bm"]), when, me("si10", MEDICOES), to, f"BM {n:02d} - {o['nome']} - {MESES[int(m['mes'][5:]) - 1]}/{m['mes'][:4]}",
               body, cc=[P(eng)["email"]], attach=att, kind="bm", ref=m["bm"])
        if m["data_aprovacao"] and dd(m["data_aprovacao"]) <= P1:
            ap = dd(m["data_aprovacao"])
            txt = r.choice(["Aline, boa tarde.\n\nBM aprovado. Podem emitir a nota.\n\n", "Aprovado.\n\n",
                            f"Aline,\n\nconferi as quantidades com o {P(eng)['first']} na obra. De acordo com o BM {n:02d}.\n\n"])
            st.add(["medicoes"], ("bm", m["bm"]), at(ap, r.randint(9, 17), r.randint(0, 59)), to, MEDICOES,
                   f"RE: BM {n:02d} - {o['nome']} - {MESES[int(m['mes'][5:]) - 1]}/{m['mes'][:4]}", txt + f"{cp['name']}\n{cp['role']}",
                   cc=[P(eng)["email"], FIN], kind="bm_aprovado", ref=m["bm"])
        elif m["bm"] == "BM-203-06":
            st.add(["medicoes"], ("bm", m["bm"]), at("2026-11-30", 11, 12), addr("Rogério Paiva", "adm@vitamater.med.br"), MEDICOES,
                   f"RE: BM {n:02d} - {o['nome']} - novembro/2026",
                   "Aline, bom dia.\n\nA Dra. Cecília só vai aprovar a medição final depois da vistoria das pendências (lista enviada ao André). "
                   "Previsão de vistoria: 10/12.\n\nRogério Paiva\nAdministrador - Clínica Vita Mater", kind="bm", ref=m["bm"])


def _bm_bytes(m):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        from reportlab.lib.pagesizes import A4, landscape
        D.build_pdf(p, ME.story(m), title="", on_page=on_page_factory("", land=True), pagesize=landscape(A4), margins=(15, 15, 26, 16))
        return open(p, "rb").read()


def aditivo_mails(st):
    for a in ADIT:
        d = dd(a["data"])
        if d < P0:
            continue
        o = OBRAS[a["obra"]]
        to, cp = cli(o["cliente"], 0)
        from .contratos import CDIR
        nm = {"AD-201-03": "Aditivo 3 Pampulha - porcelanato 80x80 assinado.pdf", "AD-202-01": "Aditivo 01 Savassi - brises ACM.pdf",
              "AD-203-01": "ADITIVO 1 - BLINDAGEM RX - VITA MATER.pdf"}[a["id"]]
        path = os.path.join(DRIVE("Contratos de empreitada", CDIR[o["cliente"]]), nm)
        att = [(nm, open(path, "rb").read(), "application/pdf")] if os.path.exists(path) else []
        st.add(["medicoes"], ("ad", a["id"]), at(d, 17, 10), addr("Beatriz Araújo", P("si13")["email"]), to,
               f"Termo aditivo nº {a['numero']} - contrato {o['contrato']} - assinado",
               f"Prezados,\n\nSegue o termo aditivo nº {a['numero']} assinado pelas partes: {a['objeto'].lower()} "
               f"({brl(a['valor'])}).\n\nAline, favor incluir os itens na planilha de medição.\n\nAtenciosamente,\nBeatriz Araújo\nAdvogada - Construtora Serra do Ipê",
               cc=[MEDICOES, P("si04")["email"]], attach=att, kind="aditivo", ref=a["id"])
    # ALT-01 quote by email (before the addendum)
    to, cp = cli("C1", 0)
    st.add(["medicoes"], ("alt", "01"), at("2026-06-17", 16, 55), me("si05"), to, "Pampulha - porcelanato 80x80 áreas comuns - diferença",
           "Mônica,\n\nconforme conversamos, segue a composição da diferença para o porcelanato 80x80 polido retificado nas áreas comuns:\n"
           "- material: R$ 21,70/m² (diferença sobre o 60x60 com perda)\n- mão de obra de assentamento: R$ 10,58/m²\n"
           "Total: R$ 32,28/m² x 1.450 m² = R$ 46.806,00\n\nAbraço,\n" + firma("si05"), cc=[MEDICOES, P("si13")["email"]], kind="alteracao", ref="ALT-01")
    to, cp = cli("C2", 1)
    st.add(["medicoes"], ("alt", "04"), at("2026-08-25", 15, 30), me("si07"), to, "Savassi - brises ACM fachada norte - proposta",
           "Laura,\n\nsegue a proposta para os brises verticais em ACM bronze da fachada norte conforme a revisão R04: 400 m² a "
           "R$ 468,25/m² = R$ 187.300,00, com estrutura auxiliar e instalação. Prazo: novembro.\n\nAndré\n\n" + firma("si07"),
           cc=[MEDICOES, "thiago.rezende@mantiqueiraoffice.com.br"], kind="alteracao", ref="ALT-04")
    to, cp = cli("C3", 0)
    st.add(["medicoes"], ("alt", "07"), at("2026-07-30", 18, 0), me("si07"), to, "Vita Mater - blindagem sala de raio-X",
           "Dra. Cecília,\n\nsegue a proposta da blindagem da sala 104: argamassa baritada nas paredes e no piso e porta plumbífera, "
           "R$ 58.000,00. O cálculo de blindagem e o laudo de radioproteção ficam a cargo da clínica.\n\nAndré Souza\n\n" + firma("si07"),
           cc=[MEDICOES, "adm@vitamater.med.br"], kind="alteracao", ref="ALT-07")


# ------------------------------------------------------------------ fernanda.costa@
def fernanda(st):
    to, kc = addr("Kátia Mendes", "financeiro@venturaincorporadora.com.br"), None
    from .base import RES as RS
    cau = RS["caucao_buritis"]
    st.add(["fernanda", "financeiro"], ("caucao", "198"), at("2026-10-20", 14, 5), to, FER, "Devolução de caução - Residencial Alto Buritis",
           f"Fernanda, boa tarde.\n\nConforme o termo de recebimento definitivo de 30/09, efetuamos hoje a devolução da caução do contrato "
           f"CT-2024-007 no valor de {brl(cau['devolvida'])}.\n\nRetivemos R$ 85.000,00 até a conclusão das 3 pendências registradas no termo "
           "(junta de dilatação da garagem, vidros do hall e fissuras no muro de divisa). Assim que o Paulo vistoriar, liberamos o saldo.\n\n"
           "Att,\nKátia Mendes\nFinanceiro - Ventura Incorporadora", cc=["paulo@venturaincorporadora.com.br", FIN], kind="caucao")
    st.add(["fernanda", "financeiro"], ("caucao", "198"), at("2026-10-20", 16, 40), me("si02"), "financeiro@venturaincorporadora.com.br",
           "RE: Devolução de caução - Residencial Alto Buritis",
           "Kátia, recebido. O Carlos está com as 3 pendências programadas até 30/11.\n\nFernanda", cc=[FIN, P("si05")["email"]], kind="caucao")
    # accountant: taxes each month
    for t in IMPOSTOS:
        if not t["pago_em"] or not (P0 <= dd(t["vencimento"]) <= P1) or t["codigo_receita"] not in ("8109", "2089", "1082"):
            continue
        d = dd(t["vencimento"]) - dt.timedelta(days=4)
        comp = t["competencia"]
        same = [x for x in IMPOSTOS if x["competencia"] == comp and x["vencimento"][:7] == t["vencimento"][:7]]
        body = (f"Fernanda, bom dia.\n\nSeguem os valores apurados da competência {comp}:\n"
                + "\n".join(f"- {x['tributo']} (código {x['codigo_receita']}): {brl(x['valor'])} - vencimento {fd(dd(x['vencimento']))}" for x in same)
                + "\n\nAs guias estão no portal da contabilidade.\n\nAtenciosamente,\nMárcio Drummond\nContabilidade Liberdade Ltda.")
        st.add(["fernanda"], ("contab", t["competencia"], t["codigo_receita"]), at(d, 9, 30), "Márcio Drummond <marcio@contabilidadeliberdade.com.br>",
               FER, f"Impostos competência {comp} - Serra do Ipê", body, cc=[FIN], kind="contador")
    # payroll totals from HR (sensitive)
    for f in rows("folha_resumo.csv"):
        y, m = int(f["competencia"][:4]), int(f["competencia"][5:])
        if (y, m) < (2026, 6):
            continue
        d = dt.date(*add_months(y, m, 1), 3)
        st.add(["fernanda"], ("folha", f["competencia"]), at(d, 10, 15), me("si11"), FER, f"Resumo da folha {m:02d}/{y}",
               f"Fernanda,\n\nresumo da folha de {MESES[m - 1]}:\n- empregados: {f['empregados']}\n- salários brutos: {brl(f['salario_bruto'])}\n"
               f"- INSS dos empregados: {brl(f['inss_empregados'])}\n- IRRF: {brl(f['irrf'])}\n- líquido: {brl(f['liquido'])} (adiantamento de "
               f"{brl(f['adiantamento_dia20'])} já pago no dia 20)\n- encargos patronais (INSS, RAT, terceiros): {brl(f['inss_patronal_rat_terceiros'])}\n"
               f"- FGTS: {brl(f['fgts'])}\n\nRenata\nDepartamento Pessoal", kind="folha")
    # the bank's monthly notice
    for (y, m) in PMONTHS:
        d = dt.date(*add_months(y, m, 1), 1) if m < 11 else None
        if d and d <= P1:
            st.add(["fernanda"], ("extrato", y, m), at(d, 7, 5), "Banco Inconfidência <avisos@bancoinconfidencia.com.br>", FER,
                   f"Seu extrato de {MESES[m - 1]} está disponível", "Prezado cliente,\n\nO extrato mensal da conta 18233-5 já está disponível "
                   "no Internet Banking Empresas.\n\nBanco Inconfidência", kind="banco")
    # result per site to Ricardo (finance only)
    for (y, m) in [(2026, 8), (2026, 10)]:
        path_bytes = resultado_xlsx(y, m)
        st.add(["fernanda"], ("dre", y, m), at(dt.date(y, m, 1) + dt.timedelta(days=40), 19, 10), me("si02"), P("si01")["email"],
               f"Resultado por obra - acumulado até {MESES[m - 1]}", "Ricardo,\n\nsegue o resultado gerencial por obra (medido x custo "
               "apropriado no Sienge). A Pampulha segue abaixo da margem orçada por causa do aço e do porcelanato. Não repassar às obras.\n\nFernanda",
               attach=[(f"Resultado por obra {MESES_AB[m - 1]}-{y % 100}.xlsx", path_bytes,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")], kind="gerencial", labels={"fernanda": "Enviados"})


def resultado_xlsx(y, m):
    upto = f"{y}-{m:02d}"
    data = [["Obra", "Medido no período jun–" + MESES_AB[m - 1] + " (R$)", "Custo apropriado (R$)", "Resultado (R$)", "Margem"]]
    from .base import FORN_BY_CREDOR
    for oid, o in OBRAS.items():
        med = sum(money(x["valor_bruto"]) for x in MED if x["obra"] == oid and "2026-06" <= x["mes"] <= upto)
        cost = sum(money(c["valor_bruto"]) for c in CP if c["obra"] == oid and "2026-06" <= c["data_emissao"][:7] <= upto)
        res = med - cost
        data.append([o["nome"], med, cost, res, (res / med).quantize(Decimal("0.0001")) if med else None])
    return D.xlsx_bytes([{"name": "Resultado", "rows": data, "formats": {1: "#,##0.00", 2: "#,##0.00", 3: "#,##0.00", 4: "0.0%"},
                          "widths": {"A": 34}}], creator="Fernanda Costa", when=dt.date(y, m, 1) + dt.timedelta(days=40))


# ------------------------------------------------------------------ noise
NOISE = [
    ("Boletim Construção Minas <newsletter@boletimconstrucaominas.com.br>", "Boletim semanal: preços de insumos e INCC do mês",
     "Nesta edição: alta do aço em setembro, previsão de chuvas para o período e as novas regras da NR-18.\n\nPara descadastrar, clique aqui."),
    ("Depósito Cabana <promo@depositocabana.com.br>", "Ofertas da semana: argamassa e cimento com 8% OFF",
     "Aproveite! Promoção válida até sábado ou enquanto durarem os estoques."),
    ("Webinar Obra Segura <eventos@obrasegura.com.br>", "Convite: webinar sobre gestão de SST em canteiros",
     "Inscreva-se gratuitamente no webinar desta quinta às 19h."),
    ("LinkedIn <messages-noreply@linkedin.example.invalid>", "Você apareceu em 9 pesquisas esta semana", "Veja quem pesquisou seu perfil."),
    ("Suporte TI Serra do Ipê <ti@" + DOMAIN + ">", "Manutenção programada do servidor de arquivos - sábado", "O servidor ficará indisponível das 8h às 12h."),
    ("Premiação Recebida <premio@sorteio-brasil.example.invalid>", "PARABÉNS! Você foi selecionado(a)", "Clique para resgatar seu prêmio de R$ 5.000,00."),
    ("Correios Rastreamento <rastreio@entrega-pendente.example.invalid>", "Sua encomenda está retida - taxa pendente", "Pague a taxa para liberar a entrega."),
    ("Banco Inconfidência <avisos@bancoinconfidencia.com.br>", "Novidades: antecipação de recebíveis com taxa especial", "Simule no Internet Banking Empresas."),
    ("RH Serra do Ipê <" + P("si11")["email"] + ">", "Lembrete: campanha de vacinação na obra", "Vacinação contra gripe nas obras na próxima terça."),
]


def noise(st, box, n):
    for k in range(n):
        r = R("noise", box, k)
        d = P0 + dt.timedelta(days=r.randint(0, (P1 - P0).days))
        frm, subj, body = r.choice(NOISE)
        spam = "example.invalid" in frm
        st.add([box], ("noise", box, k), at(d, r.randint(6, 22), r.randint(0, 59)), frm, BOXES[box], subj, body, kind="ruido",
               labels={box: "Spam" if spam else "Caixa de entrada,Atualizações"})


# ------------------------------------------------------------------ build mboxes
def build(sample=False):
    st = Store()
    nfe_list = NFE if not sample else [n for n in NFE if n["trap"] in ("cancelada", "cancelada_substituta", "obra_errada")][:3]
    for n in nfe_list:
        nfe_mail(st, n)
    canc = [n for n in NFE if n["status"] == "cancelada"]
    for n in canc:
        cancel_mail(st, n, None)
    for s in (NFSE_REC if not sample else NFSE_REC[:2]):
        nfse_rec_mail(st, s)
    for n in [x for x in NFSE if x["no_periodo"] == "true"][: (None if not sample else 2)]:
        nfse_sent(st, n)
    receipts(st)
    glosa_and_delay(st)
    rentals(st)
    if not sample:
        pc_mails(st)
    else:
        pc_mails(st, PEDIDOS[:2])
    compras_special(st)
    bm_mails(st)
    aditivo_mails(st)
    fernanda(st)
    counts = defaultdict(int)
    for m in st.msgs:
        for b in m["boxes"]:
            counts[b] += 1
    for b in BOXES:
        noise(st, b, max(3, counts[b] // 9))
    return st


def labels_for(m, box):
    if box in m["labels"]:
        return m["labels"][box]
    mine = BOXES[box]
    sent = mine in m["frm"] or (box == "fernanda" and FER in m["frm"])
    lab = "Enviados" if sent else "Caixa de entrada"
    if m["kind"] in ("nfe_recebida", "nfse_recebida"):
        lab += ",Notas fiscais"
    if m["kind"] in ("bm", "bm_aprovado"):
        lab += ",Medições"
    return lab + ",Aberto"


def run():
    st = build(sample=Out.sample)
    out = []
    per_box = defaultdict(list)
    for m in sorted(st.msgs, key=lambda x: (x["when"], x["mid"])):
        for b in m["boxes"]:
            per_box[b].append(m)
    for b, msgs in per_box.items():
        box_mail = BOXES[b]
        mb = D.Mailbox(os.path.join(tempfile.gettempdir(), "unused"))
        for m in msgs:
            to = m["to"]
            data = D.eml_bytes(frm=m["frm"], to=to, cc=m["cc"], subject=m["subject"], date=m["when"], body=m["body_full"],
                               msgid=m["mid"], in_reply_to=m["in_reply_to"], references=m["refs"] or None, attachments=m["attach"],
                               headers={"X-GM-THRID": str(int(D.h("thr", m["thread"], n=12), 16)), "X-Gmail-Labels": labels_for(m, b)})
            mb.items.append((m["when"], "x", data))
        path = GMAIL(box_mail, "Takeout", "E-mail", "Todos os e-mails, incluindo Spam e Lixeira.mbox")
        _write_mbox(path, mb.items)
        out.append({"caixa": box_mail, "path": path, "mensagens": len(msgs)})
    index = []
    for m in sorted(st.msgs, key=lambda x: (x["when"], x["mid"])):
        index.append({"message_id": m["mid"], "fecha": m["when"].isoformat(), "de": m["frm"], "para": m["to"] if isinstance(m["to"], str) else ", ".join(m["to"]),
                      "cc": ", ".join(m["cc"]) if isinstance(m["cc"], list) else (m["cc"] or ""), "asunto": m["subject"],
                      "buzones": "|".join(BOXES[b] for b in m["boxes"]), "adjuntos": "|".join(a[0] for a in m["attach"]),
                      "tipo": m["kind"], "ref": m["ref"]})
    return out, index


def _write_mbox(path, items):
    import mailbox
    D.ensure_dir(path)
    if os.path.exists(path):
        os.remove(path)
    mb = mailbox.mbox(path, create=True)
    for when, _, data in sorted(items, key=lambda x: x[0]):
        msg = mailbox.mboxMessage(data.replace(b"\r\n", b"\n"))
        msg.set_from("MAILER-DAEMON", when.astimezone(dt.timezone.utc).timetuple())
        mb.add(msg)
    mb.flush()
    mb.close()
