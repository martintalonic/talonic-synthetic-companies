"""WhatsApp: group chats exported from the engineers' and the procurement coordinator's phones.

Format of an Android export in Portuguese: `dd/mm/aaaa hh:mm - Nome: mensagem`, continuation lines without a prefix,
`IMG-aaaammdd-WAnnnn.jpg (arquivo anexado)` for photos exported with the chat, `<Mídia oculta>` for audio and video that
were never downloaded, `Mensagem apagada`, `<Mensagem editada>`. Contact names are the ones saved on the exporting phone.

Key messages (the changes, the rain, the wrong delivery, the emergency purchase) are scripted from the truth; the daily
chatter is generated from the site diary, the deliveries (NF-e) and the measurement calendar."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from . import fotos
from .base import (D, Out, WA, OBRAS, ALTS, NFE, NFEI, FORN, MED, NFSE, DIARIO_ROWS, RES, CLIENT_PEOPLE, P, R, dd, money,
                   brl, fd, item_of, P0, P1, MESES, digits, cphone)

PHONES = {
    "carlos": {"self": "si05", "names": {
        "si05": "Carlos Pereira", "si06": "Marcos Mestre", "x03": "Valdir Estrutura", "x04": "Cleiton Almox",
        "si10": "Aline Medições", "si04": "Eduardo Martins", "si08": "Patrícia Suprimentos", "x06": "Tatiane Compras",
        "C1:0": "Mônica Fiscal Lagoa", "C1:1": "Heitor Orvalho", "si01": "Ricardo Almeida", "x09": None, "x08": "Sebastião Mestre",
        "C4:0": "Paulo Ventura", "C4:1": None}},
    "andre": {"self": "si07", "names": {
        "si07": "André Souza", "x01": "Josué Mestre Savassi", "x05": "Reginaldo Almox", "x02": "Lucas Teixeira",
        "si10": "Aline", "si04": "Eduardo", "x06": "Tatiane", "si08": "Patrícia Lima", "x09": "Priscila Medições",
        "C2:0": "Thiago Mantiqueira", "C2:1": "Laura Arquiteta", "C2:2": None, "C3:0": "Dra Cecília Vita Mater",
        "C3:1": "Rogério Adm Clínica"}},
    "patricia": {"self": "si08", "names": {
        "si08": "Patrícia Lima", "x06": "Tati", "si05": "Carlos Eng Pampulha", "si07": "André Souza Savassi", "si06": "Marcos",
        "x01": "Josué", "x04": "Cleiton", "x05": "Reginaldo Savassi", "si03": "Juliana Financeiro", "x02": "Lucas Vita",
        "x03": "Valdir"}},
}
GROUPS = [
    ("g1", "Pampulha Lagoa Serena x Serra do Ipê", "Pampulha | Lagoa Serena x Serra do Ipê", "carlos", "OB-201"),
    ("g2", "Obra Mirante Pampulha", "Obra Mirante Pampulha", "carlos", "OB-201"),
    ("g3", "Savassi Mantiqueira x Serra do Ipê", "Savassi | Mantiqueira x Serra do Ipê", "andre", "OB-202"),
    ("g4", "Savassi Corporate - Obra", "Savassi Corporate - Obra", "andre", "OB-202"),
    ("g5", "Reforma Vita Mater", "Reforma Vita Mater", "andre", "OB-203"),
    ("g6", "Compras Obras SDI", "Compras Obras SDI", "patricia", None),
    ("g7", "Alto Buritis - Entrega", "Alto Buritis - Entrega", "carlos", "OB-198"),
]
GROUP_BY = {g[0]: g for g in GROUPS}


def who(phone, pid):
    nm = PHONES[phone]["names"].get(pid, "__missing__")
    if nm is None or nm == "__missing__":
        if pid.startswith("n:"):
            return cphone(pid)
        if pid.startswith("C"):
            c, k = pid.split(":")
            return cphone(CLIENT_PEOPLE[c][int(k)]["name"])
        return P(pid)["cel"]
    return nm


# ------------------------------------------------------------------ scripted messages
def T(d, hm):
    h, m = map(int, hm.split(":"))
    return dt.datetime(d.year, d.month, d.day, h, m)


def d_(s):
    return dt.date.fromisoformat(s)


def scripted():
    """(group, datetime, author, text, media) - media: None | ('img', kind) | 'audio' | 'video' | 'deleted'."""
    S = []
    a = lambda g, day, hm, who_, txt, media=None: S.append((g, T(d_(day), hm), who_, txt, media))  # noqa: E731
    # ALT-01 porcelanato 80x80 (Pampulha)
    a("g1", "2026-06-12", "10:14", "C1:0", "Carlos, bom dia. A diretoria decidiu trocar o porcelanato das áreas comuns (hall, salão de festas e circulações) pro 80x80 retificado, mesmo padrão do decorado. Consegue me passar a diferença?")
    a("g1", "2026-06-12", "10:31", "si05", "Bom dia Mônica. Consigo sim, vou cotar com a Serra Azul e te passo até quarta")
    a("g1", "2026-06-17", "16:48", "si05", "Mônica, diferença do 80x80 polido retificado: R$ 32,28/m² (material + perda + mão de obra de assentamento maior). São 1.450 m² de área comum = R$ 46.806,00. Mando a planilha por e-mail também")
    a("g1", "2026-06-18", "09:02", "C1:0", "Aprovado Carlos. Vou pedir pro jurídico de vocês fazer o aditivo, a Beatriz né?")
    a("g1", "2026-06-18", "09:05", "si05", "Isso, Beatriz Araújo. Já encaminho pra ela 👍")
    # ALT-02 pontos de AC e USB (never measured)
    a("g1", "2026-07-06", "18:42", "C1:1", "Carlos, boa tarde. Os corretores estão pedindo ponto de ar condicionado também no segundo quarto, e tomada USB na cozinha e na sala. Dá pra incluir nos 64 aptos?")
    a("g1", "2026-07-07", "08:15", "si05", "Bom dia Heitor. Dá sim, estamos fechando a infra elétrica do 9º pra cima agora, é a hora de fazer. Vou levantar o custo e passo pra Mônica")
    a("g1", "2026-07-08", "17:30", "si05", "Mônica, segue o levantamento:\n- ponto de AC no 2º quarto (dreno, tubulação frigorígena e tomada 220V)\n- 2 tomadas USB por apartamento (cozinha e sala)\nR$ 1.760,00 por apartamento x 64 = R$ 112.640,00\nA gente executa até outubro junto com a infra, sem impacto no prazo")
    a("g1", "2026-07-08", "17:31", "si05", None, ("img", "paper:Croqui ponto AC 2º quarto|dreno + tubulação + tomada 220V|USB: cozinha e sala|64 aptos"))
    a("g1", "2026-07-09", "10:04", "C1:0", "Carlos, falei com o Heitor. Pode tocar. Depois a gente formaliza 👍")
    a("g1", "2026-07-09", "10:05", "si05", "Combinado, obrigado Mônica!")
    a("g2", "2026-07-13", "07:20", "si05", "Bom dia pessoal. Marcos e Valdir, a partir de hoje incluir ponto de AC no 2º quarto e as 2 USB em todos os aptos, conforme o croqui. O cliente aprovou. Começar pelo 9º andar")
    a("g2", "2026-07-13", "07:20", "si05", None, ("img", "paper:Croqui ponto AC 2º quarto|dreno + tubulação + tomada 220V|USB: cozinha e sala|64 aptos"))
    a("g2", "2026-07-13", "07:34", "si06", "Bom dia. Beleza Carlos, vou passar pro pessoal da JR")
    a("g2", "2026-08-27", "18:10", "si05", "Aline, os pontos extras de AC e USB da Pampulha já estão em 60% dos aptos")
    a("g2", "2026-08-27", "18:25", "si10", "Carlos, me manda o aditivo assinado que eu incluo na planilha")
    a("g2", "2026-08-27", "18:26", "si05", "Beleza, vou ver com a Beatriz")
    a("g2", "2026-10-23", "16:55", "si06", "Carlos, terminamos os pontos extras de ar do 16º. Fechou todos os 64")
    a("g2", "2026-10-23", "16:56", "si06", None, ("img", "eletrica"))
    a("g2", "2026-10-23", "17:02", "si05", "Show Marcos 👏")
    # ALT-03 impermeabilização extra (measured without addendum)
    a("g1", "2026-08-24", "11:40", "si05", "Mônica, na laje do térreo sobre o subsolo o projeto prevê só pintura asfáltica. Com as jardineiras em cima eu recomendo manta 4mm. São 310 m² x R$ 125,48 = R$ 38.898,80. Posso fazer?")
    a("g1", "2026-08-27", "15:22", "C1:0", "Pode fazer Carlos. Ok")
    a("g6", "2026-09-09", "17:48", "si05", "Patrícia, preciso de 36 rolos de manta asfáltica 4mm pra amanhã cedo na Pampulha. É o serviço extra da laje do térreo, a equipe da Sol Nascente começa quinta")
    a("g6", "2026-09-09", "17:55", "si08", "Carlos, sem pedido no sistema não sai amanhã. Vou comprar direto na Impermax e regularizo depois")
    a("g6", "2026-09-09", "18:02", "si05", "Pode ser, obrigado!")
    a("g6", "2026-09-10", "08:47", "x04", None, ("img", "paper:Impermax - 36 rolos manta 4mm|entregue obra Pampulha|Cleiton 10/09"))
    a("g6", "2026-09-10", "08:47", "x04", "Chegou a manta")
    # ALT-09 supressão churrasqueira (still measured)
    a("g1", "2026-09-18", "14:20", "C1:1", "Carlos, a diretoria decidiu tirar a churrasqueira e o espaço gourmet da cobertura. Vamos entregar o espaço livre e o condomínio decide depois. Pode suspender esse item?")
    a("g1", "2026-09-18", "14:52", "si05", "Heitor, ainda não começamos a churrasqueira. Suspendo sim. A Mônica confirma?")
    a("g1", "2026-09-22", "09:15", "C1:0", "Confirmando: item 13.2 (churrasqueira e espaço gourmet da cobertura) suprimido. Não executar.")
    a("g1", "2026-09-22", "09:21", "si05", "Ok Mônica, anotado. Não vamos executar.")
    a("g2", "2026-09-22", "09:30", "si05", "Pessoal, a churrasqueira da cobertura foi cancelada pelo cliente. Não mobilizar nada lá")
    # ALT-11 cobertura rampa (no answer)
    a("g1", "2026-10-14", "10:05", "si05", "Mônica, com essa chuva a rampa da garagem tá virando cachoeira. Sugiro cobertura em policarbonato alveolar sobre a rampa. Fica R$ 41.300,00 com a estrutura metálica. Quer que eu mande proposta formal?")
    a("g1", "2026-10-15", "08:40", "C1:0", "Vou levar pra diretoria e te falo")
    # ALT-04 brises (with addendum) - discussed by email, mentioned here
    a("g3", "2026-08-03", "15:12", "C2:1", "André, mandei por e-mail a revisão R04 da fachada com os brises em ACM na fachada norte. Consegue orçar?")
    a("g3", "2026-08-03", "15:20", "si07", "Recebi Laura. Orço essa semana")
    a("g3", "2026-09-02", "11:04", "C2:0", "André, aprovado o orçamento dos brises (187,3 mil). Pede pra Beatriz mandar o aditivo")
    # ALT-05 shaft (never measured)
    a("g3", "2026-07-10", "09:33", "C2:0", "André, bom dia. O restaurante do térreo fechou contrato com a gente. Vão precisar de um shaft de exaustão do 1º ao 8º, do lado da escada. Dá pra fazer em drywall RF?")
    a("g3", "2026-07-10", "09:51", "si07", "Bom dia Thiago. Dá sim. Vou ver com a Belo Vale e te passo")
    a("g3", "2026-07-13", "17:12", "si07", "Thiago, shaft 60x80 cm em placa RF dupla, do 1º ao 8º, com as portinholas de inspeção: R$ 64.200,00 com material. Executo em agosto")
    a("g3", "2026-07-14", "08:22", "C2:0", "Ok André, aprovado. Pode seguir")
    a("g4", "2026-08-10", "07:40", "si07", "Josué, começar hoje o shaft da exaustão do restaurante, do 1º ao 8º. Belo Vale manda a equipe")
    a("g4", "2026-09-18", "16:30", "x01", "Shaft da exaustão concluído até o 8º")
    a("g4", "2026-09-18", "16:30", "x01", None, ("img", "drywall"))
    # ALT-10 esquadrias linha 30 (refused)
    a("g3", "2026-08-11", "10:12", "si07", "Thiago, pra fachada sul nos pavimentos altos eu sugiro trocar a esquadria da linha 25 pela linha 30 por causa do vento. Diferença de R$ 73.900,00. Quer que eu formalize?")
    a("g3", "2026-08-12", "09:01", "C2:0", "Não André, mantém a linha 25 do contrato. A estrutural já validou")
    a("g3", "2026-08-12", "09:03", "si07", "Ok, mantido")
    # ALT-06 reforço laje academia (approved by audio)
    a("g3", "2026-09-21", "16:05", "C2:1", "André, o layout da academia no 7º ficou com equipamentos pesados. O calculista pediu reforço da laje pra 500 kgf/m². Vamos precisar de fibra de carbono. Me manda o orçamento?")
    a("g3", "2026-09-22", "11:18", "si07", None, "audio")
    a("g3", "2026-09-22", "11:20", "si07", "Laura e Thiago, expliquei no áudio: fica 91,5 mil com a fibra, os chumbadores e a equipe especializada. 3 semanas a partir de 05/10")
    a("g3", "2026-09-23", "08:44", "C2:0", None, "audio")
    a("g3", "2026-09-23", "08:45", "C2:0", "Conforme áudio, ok. Pode programar")
    a("g4", "2026-10-05", "07:15", "si07", "Josué, hoje começa a equipe da fibra de carbono na laje do 7º. Liberar a área")
    a("g4", "2026-10-27", "17:20", "x01", "Terminaram o reforço do 7º")
    # Rain and the slab pour
    laje = RES["laje_savassi_out"]
    a("g4", "2026-10-14", "06:12", "x01", "Chovendo muito aqui. Vamos segurar a concretagem de amanhã?")
    a("g4", "2026-10-14", "06:40", "si07", "Vamos ver a previsão até meio dia")
    a("g4", "2026-10-14", "12:05", "x01", None, ("img", "ext-rain"))
    a("g4", "2026-10-14", "12:06", "x01", "Não para de chover")
    a("g4", "2026-10-15", "06:25", "x01", "Concretagem cancelada. Avisei a Itatiaia às 6h")
    a("g4", "2026-10-15", "06:31", "si07", "Ok. Remarca pra próxima janela sem chuva")
    a("g4", "2026-10-20", "16:10", "si07", f"Concretagem da laje do {laje['laje']} remarcada pra amanhã 7h. Itatiaia confirmada, {laje['m3']} m³")
    a("g4", "2026-10-21", "15:52", "x01", None, ("img", "laje"))
    a("g4", "2026-10-21", "15:52", "x01", f"Laje do {laje['laje']} concretada ✅")
    # Wrong delivery of ceramic blocks at Savassi
    wrong = next(n for n in NFE if n["trap"] == "obra_errada")
    a("g4", wrong["data_emissao"], "10:22", "x05", f"André, chegou caminhão da Paraopeba com bloco cerâmico 14 e 9. Aqui a gente usa bloco de concreto. Mas o motorista disse que a nota é pra cá")
    a("g4", wrong["data_emissao"], "10:23", "x05", None, ("img", "paper:CERAMICA PARAOPEBA|NF-e " + wrong["numero"] + "|bloco ceramico 14x19x29|entrega: obra Savassi"))
    a("g4", wrong["data_emissao"], "10:41", "si07", "Deve ser da Pampulha. Descarrega no canto do térreo que eu vejo com a Patrícia")
    a("g6", wrong["data_emissao"], "10:45", "si07", f"Patrícia, chegou bloco cerâmico da Paraopeba aqui no Savassi, NF {wrong['numero']}. Isso é da Pampulha?")
    a("g6", wrong["data_emissao"], "11:02", "si08", f"É do pedido {wrong['pc']} da Pampulha. Vou ver com a Paraopeba o que aconteceu com o endereço")
    a("g6", "2026-09-10", "07:52", "si06", "Patrícia os blocos vão vir quando? Estamos sem bloco 14 no 12º")
    a("g6", "2026-09-10", "08:15", "si08", "Marcos, foram entregues no Savassi por engano. Vou mandar buscar")
    # Vita Mater: X-ray shielding (addendum), suspension, conductive vinyl (never measured)
    a("g5", "2026-06-01", "07:30", "si07", "Bom dia a todos. Hoje começamos a mobilização. O Lucas fica residente na obra")
    a("g5", "2026-07-28", "14:10", "C3:0", "André, decidimos mudar o raio-X para a sala 104. Vai precisar de blindagem. Consegue orçar?")
    a("g5", "2026-07-30", "18:02", "si07", "Dra Cecília, mandei por e-mail: argamassa baritada + porta plumbífera, R$ 58.000,00, com o laudo do físico de radioproteção por conta de vocês")
    a("g5", "2026-08-03", "09:12", "C3:0", "Aprovado. Manda o aditivo pra eu assinar")
    a("g5", "2026-08-31", "17:05", "C3:1", "André, a Dra. Cecília quer manta condutiva no centro cirúrgico e na hemodinâmica (1º e 2º andar) no lugar da manta comum. O fornecedor dela já passou a especificação")
    a("g5", "2026-08-31", "17:06", "C3:1", None, ("img", "paper:Especificação manta condutiva|resistência 2,5x10^4 a 10^6 ohm|solda a quente + fita de cobre|1º e 2º andar"))
    a("g5", "2026-09-01", "10:20", "x02", "Rogério, a diferença fica R$ 27.400,00 com a solda e o aterramento da manta")
    a("g5", "2026-09-02", "08:31", "C3:0", "Autorizado. Pode comprar")
    a("g5", "2026-09-02", "08:40", "si07", "Obrigado Dra. Lucas, pode pedir pra Patrícia")
    a("g5", "2026-09-04", "15:00", "C3:1", "André, a Vigilância Sanitária vem fazer vistoria. A diretoria pediu pra suspender a obra de 08 até 17/09. Desculpa o transtorno")
    a("g5", "2026-09-04", "15:22", "si07", "Entendido Rogério. Desmobilizamos na segunda e voltamos dia 18")
    a("g5", "2026-09-18", "07:10", "x02", "Retomamos hoje")
    a("g5", "2026-11-13", "17:40", "x02", "Manta condutiva instalada no 1º e no 2º. Falta só o teste de resistência")
    a("g5", "2026-11-13", "17:40", "x02", None, ("img", "piso"))
    a("g5", "2026-11-26", "18:15", "si07", "Dra Cecília, mandamos hoje a medição final por e-mail. Pendências da lista de vocês: 11 itens, todos em andamento")
    # Pampulha: lack of blocks (diary 11-12/08)
    a("g2", "2026-08-11", "07:12", "si06", "Bloco não chegou. Caminhão da Paraopeba quebrou na BR. Remanejei a turma da alvenaria pra limpeza")
    a("g2", "2026-08-11", "07:30", "si05", "Patrícia tá vendo. Segura aí")
    a("g6", "2026-08-11", "07:33", "si05", "Patrícia, Paraopeba não entregou o bloco na Pampulha, caminhão quebrou. Tem como outra?")
    a("g6", "2026-08-11", "08:05", "si08", "Liguei. Só amanhã à tarde. Sem estoque em outro fornecedor com esse prazo")
    a("g2", "2026-08-12", "16:40", "si06", "Chegou o bloco agora 16h. Amanhã volta tudo normal")
    # Porcelanato price
    a("g6", "2026-09-28", "10:15", "x06", "Patrícia, a Serra Azul mandou tabela nova com +7,2% a partir de outubro")
    a("g6", "2026-09-28", "10:32", "si08", "Não aceitei. O pedido de outubro vai na tabela antiga, está no contrato de fornecimento")
    # Buritis delivery
    a("g7", "2026-07-31", "17:10", "si05", "Paulo, termo de recebimento provisório assinado. Obrigado pela parceria! Lista de pendências com o Sebastião")
    a("g7", "2026-07-31", "17:40", "C4:0", "Obrigado Carlos. Vamos acompanhar as pendências")
    a("g7", "2026-09-30", "16:20", "C4:0", "Carlos, assinamos o definitivo hoje. Ficaram aqueles 3 itens (junta da garagem, vidros do hall e muro). Sobre a caução, a Kátia vai falar com a Fernanda")
    a("g7", "2026-09-30", "16:35", "si05", "Combinado Paulo. Os 3 itens até 30/11")
    return S


# ------------------------------------------------------------------ routine chatter
def deliveries(oid):
    out = defaultdict(list)
    for n in NFE:
        if n["obra_entrega"] == oid and n["status"] != "cancelada" and n["trap"] != "obra_errada":
            out[dd(n["data_emissao"])].append(n)
    return out


MAT = {"F01": "o concreto", "F02": "o aço", "F03": "material do Cabana", "F04": "o bloco", "F05": "material elétrico",
       "F06": "as conexões da Hidro Minas", "F07": "o porcelanato", "F08": "as esquadrias", "F09": "a tinta", "F10": "a manta",
       "F11": "a madeira"}
CLIMA = {"chuvoso": ["Chovendo aqui", "Muita chuva", "Chuva forte agora", "Começou a chover"],
         "nublado": ["Tempo fechado", "Nublado mas sem chuva"], "bom": []}
ACT = {
    "alvenaria": ["Alvenaria do {f} adiantada", "Terminando alvenaria do {f}", "Bloco acabando no {f}, precisa subir mais"],
    "concreto": ["Concretagem programada pra semana que vem", "Fôrma do próximo pavimento montada", "Armação conferida"],
    "eletrica": ["Pessoal da JR no {f}", "Infra elétrica do {f} ok"],
    "hidr": ["Hidrotec testando a pressão no {f}", "Teste de estanqueidade ok"],
    "reboco": ["Reboco interno avançando", "Gesso liso no {f}"],
    "piso": ["Contrapiso do {f} liberado", "Porcelanato no {f}"],
    "pint": ["Pintura no {f}", "Massa corrida no {f}"],
    "imper": ["Manta na cobertura", "Teste de lâmina d'água rodando"],
}
GREET = ["Bom dia pessoal", "Bom dia", "Bom dia a todos", "Bdia", "Bom dia equipe"]
OK = ["Ok", "Beleza", "👍", "Show", "Blz", "Combinado", "Certo", "Ok obrigado", "Valeu", "Fechado"]


def item_kind(it, oid):
    d = item_of(oid, it)["descricao"].lower()
    for k, w in [("alvenaria", "alvenaria"), ("concreto", "concreto"), ("concreto", "armação"), ("concreto", "fôrma"),
                 ("eletrica", "elétric"), ("hidr", "hidro"), ("hidr", "tubula"), ("reboco", "reboco"), ("reboco", "gesso"),
                 ("piso", "piso"), ("piso", "contrapiso"), ("piso", "porcelanato"), ("pint", "pintura"), ("imper", "impermeab"),
                 ("imper", "manta")]:
        if w in d:
            return k
    return None


def floors(oid):
    return {"OB-201": [f"{i}º" for i in range(1, 17)], "OB-202": [f"{i}º" for i in range(1, 14)],
            "OB-203": ["1º", "2º", "3º", "4º"], "OB-198": [f"{i}º" for i in range(1, 13)]}[oid]


def routine(gid):
    from .whatsapp_dia import chatter
    return routine_base(gid) + chatter(gid)


def routine_base(gid):
    g = GROUP_BY[gid]
    oid = g[4]
    phone = g[3]
    out = []
    diary = {(r["obra"], r["data"]): r for r in DIARIO_ROWS}
    if gid in ("g2", "g4", "g5", "g7"):
        eng = "si05" if oid in ("OB-201", "OB-198") else "si07"
        mestre = {"OB-201": "si06", "OB-202": "x01", "OB-203": "x02", "OB-198": "x08"}[oid]
        almox = {"OB-201": "x04", "OB-202": "x05", "OB-203": "x02", "OB-198": "x08"}[oid]
        dl = deliveries(oid)
        d0 = P0
        while d0 <= P1:
            r = R("wa", gid, d0)
            row = diary.get((oid, d0.isoformat()))
            if row:
                if r.random() < 0.35 and gid != "g7":
                    out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 6, r.randint(30, 59)), mestre, r.choice(GREET), None))
                am, pm = row["clima_manha"], row["clima_tarde"]
                if (am == "chuvoso" or pm == "chuvoso") and r.random() < 0.7 and gid != "g7":
                    out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 7 if am == "chuvoso" else 13, r.randint(0, 59)), mestre,
                                r.choice(CLIMA["chuvoso"]) + (". Serviço externo parado" if row["praticavel"] != "sim" else ""), None))
                for n in dl.get(d0, []):
                    if r.random() < 0.75:
                        t = dt.datetime(d0.year, d0.month, d0.day, r.randint(7, 15), r.randint(0, 59))
                        txt = f"Chegou {MAT[n['fornecedor']]}" + (r.choice(["", " ok", ", conferido", ". Nota tá aqui comigo"]))
                        if n["fornecedor"] == "F01":
                            txt = r.choice(["Concretagem começando", "Primeira betoneira chegou", "Bomba posicionada, começando"])
                        out.append((gid, t, almox, txt, None))
                        if r.random() < 0.35:
                            out.append((gid, t + dt.timedelta(minutes=1), almox, None, ("img", "ext" if n["fornecedor"] == "F01" else "paper-nf:" + n["numero"] + ":" + n["fornecedor"])))
                acts = [a for a in row["itens_em_execucao"].split("|") if a]
                if acts and r.random() < 0.45 and gid != "g7":
                    it = r.choice(acts)
                    k = item_kind(it, oid)
                    if k:
                        f = r.choice(floors(oid))
                        t = dt.datetime(d0.year, d0.month, d0.day, r.randint(9, 17), r.randint(0, 59))
                        out.append((gid, t, r.choice([mestre, eng, mestre]), r.choice(ACT[k]).format(f=f + " pavimento" if r.random() < 0.4 else f), None))
                        if r.random() < 0.4:
                            kind = {"alvenaria": "alvenaria", "eletrica": "eletrica", "piso": "piso", "pint": "pintura"}.get(k, "ext")
                            out.append((gid, t + dt.timedelta(minutes=r.randint(0, 2)), mestre, None, ("img", kind)))
                        if r.random() < 0.5:
                            out.append((gid, t + dt.timedelta(minutes=r.randint(3, 40)), eng, r.choice(OK), None))
                if row["efetivo_proprio"] == "0" and r.random() < 0.5 and oid != "OB-203":
                    pass
            # measurement calendar
            if d0.day in (22, 23) and bd_(d0) and gid in ("g2", "g4", "g5") and r.random() < 0.8:
                out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 9, r.randint(0, 59)), "si10" if gid != "g4" else "si10",
                            r.choice(["Pessoal, medição fecha dia 25. Me mandem as quantidades até lá por favor",
                                      "Lembrete: quantidades da medição até dia 25 🙏", "Bom dia! Preciso das quantidades do mês até sexta"]), None))
            if gid == "g7" and d0 > dd("2026-10-31"):
                break
            d0 += dt.timedelta(days=1)
    if gid in ("g1", "g3"):
        cli = "C1" if gid == "g1" else "C2"
        eng = "si05" if gid == "g1" else "si07"
        oid = g[4]
        for m in MED:
            if m["obra"] != oid or m["no_periodo"] != "true":
                continue
            em = dd(m["data_emissao"])
            r = R("wabm", m["bm"])
            out.append((gid, dt.datetime(em.year, em.month, em.day, 17, r.randint(0, 59)), "si10",
                        f"Boa tarde! Enviamos por e-mail o BM {int(m['numero']):02d} de {MESES[int(m['mes'][5:]) - 1]}. Qualquer dúvida estamos à disposição", None))
            if m["data_aprovacao"] and dd(m["data_aprovacao"]) <= P1:
                ap = dd(m["data_aprovacao"])
                out.append((gid, dt.datetime(ap.year, ap.month, ap.day, r.randint(9, 16), r.randint(0, 59)), f"{cli}:0",
                            r.choice(["Aprovado, respondi no e-mail", f"BM {int(m['numero'])} aprovado", "Aprovei a medição, podem emitir a nota"]), None))
                out.append((gid, dt.datetime(ap.year, ap.month, ap.day, 17, r.randint(30, 59)), "si10", r.choice(OK), None))
        # visits of the inspector
        d0 = P0
        while d0 <= P1:
            r = R("visit", gid, d0)
            if d0.weekday() == 1 and r.random() < 0.55:
                out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 8, r.randint(0, 50)), f"{cli}:0",
                            r.choice(["Bom dia, passo aí amanhã às 9h pra vistoria", "Vou na obra quinta de manhã", "Amanhã visita com os corretores às 10h, ok?",
                                      "Carlos/André, amanhã às 14h visita técnica"]).replace("Carlos/André", "Carlos" if cli == "C1" else "André"), None))
                out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 8, 55), eng, r.choice(["Ok, combinado", "Estaremos aí", "👍"]), None))
            if d0.weekday() == 3 and r.random() < 0.25:
                out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 16, r.randint(0, 50)), eng, None, ("img", "ext")))
                out.append((gid, dt.datetime(d0.year, d0.month, d0.day, 16, 59), eng, r.choice(["Andamento de hoje", "Fachada hoje", "Vista geral da obra hoje"]), None))
            d0 += dt.timedelta(days=1)
    if gid == "g6":
        # purchase requests a few days before each order, confirmations
        from .base import PEDIDOS
        for p in PEDIDOS:
            r = R("wapc", p["pc"])
            if r.random() < 0.55:
                d = dd(p["data"]) - dt.timedelta(days=r.randint(1, 3))
                req = {"OB-201": "si05", "OB-202": "si07", "OB-203": "x02", "OB-198": "si05"}[p["obra"]]
                f = FORN[p["fornecedor"]]
                obra = {"OB-201": "Pampulha", "OB-202": "Savassi", "OB-203": "Vita Mater", "OB-198": "Buritis"}[p["obra"]]
                out.append(("g6", dt.datetime(d.year, d.month, d.day, r.randint(7, 17), r.randint(0, 59)), req,
                            r.choice([f"Patrícia, preciso de {MAT.get(p['fornecedor'], 'material')} pra {obra} semana que vem",
                                      f"Pedido de material {obra}: segue a lista no e-mail", f"Tati, consegue cotar {MAT.get(p['fornecedor'], 'material')} pra {obra}?"]), None))
                dp = dd(p["data"])
                out.append(("g6", dt.datetime(dp.year, dp.month, dp.day, r.randint(9, 17), r.randint(0, 59)), r.choice(["si08", "x06"]),
                            f"Pedido {p['pc']} emitido pra {f['nome_fantasia']}, entrega prevista {fd(dd(p['previsao_entrega']))[:5]}", None))
    return out


def bd_(d):
    from .base import EMP
    return d.weekday() < 5


# ------------------------------------------------------------------ render
SYS0 = ("As mensagens e as chamadas são protegidas com a criptografia de ponta a ponta. Somente as pessoas que fazem parte "
        "da conversa podem ler, ouvir e compartilhar esse conteúdo. Saiba mais")


def noise(gid, msgs):
    """Deleted messages, edited flags, stickers and the odd off-topic line."""
    out = []
    for k, m in enumerate(msgs):
        out.append(m)
        r = R("noise", gid, k, m[1])
        if r.random() < 0.015:
            out.append((m[0], m[1] + dt.timedelta(minutes=r.randint(1, 20)), m[2], None, "deleted"))
        if r.random() < 0.01:
            out.append((m[0], m[1] + dt.timedelta(minutes=r.randint(1, 30)), m[2], None, "sticker"))
        if r.random() < 0.006:
            out.append((m[0], m[1] + dt.timedelta(minutes=r.randint(1, 30)), m[2],
                        r.choice(["Alguém sabe se a Av. Antônio Carlos tá liberada?", "Quem vai no churrasco sábado?",
                                  "Galera, achei um carregador aqui no container", "Alguém viu minha trena?"]), None))
    return out


def render(gid, img_counter, sample=False):
    g = GROUP_BY[gid]
    _, folder_name, title, phone, oid = g
    msgs = [m for m in scripted() if m[0] == gid] + routine(gid)
    msgs = noise(gid, sorted(msgs, key=lambda m: (m[1], m[2], m[3] or "")))
    msgs.sort(key=lambda m: (m[1], 0 if m[4] and m[4] != "deleted" else 1))
    lines = []
    first = msgs[0][1] if msgs else dt.datetime(2026, 6, 1, 7, 0)
    start = min(first, dt.datetime(2026, 6, 1, 7, 0)) if gid != "g5" else dt.datetime(2026, 5, 28, 18, 2)
    lines.append(f"{start.strftime('%d/%m/%Y %H:%M')} - {SYS0}")
    if gid == "g5":
        lines.append(f"{start.strftime('%d/%m/%Y %H:%M')} - André Souza criou o grupo \"{title}\"")
        lines.append(f"{start.strftime('%d/%m/%Y %H:%M')} - André Souza adicionou Lucas Teixeira, Dra Cecília Vita Mater, Rogério Adm Clínica")
    folder = WA(folder_name)
    media = []
    for (_, t, au, txt, med) in msgs:
        name = who(phone, au)
        ts = t.strftime("%d/%m/%Y %H:%M")
        if med == "deleted":
            lines.append(f"{ts} - {name}: Mensagem apagada")
            continue
        if med == "audio":
            day = t.date()
            img_counter[day] = img_counter.get(day, -1) + 1
            fn = f"PTT-{day.strftime('%Y%m%d')}-WA{img_counter[day]:04d}.opus"
            media.append((fn, "audio", t))
            lines.append(f"{ts} - {name}: {fn} (arquivo anexado)")
            continue
        if med in ("video", "sticker"):
            lines.append(f"{ts} - {name}: <Mídia oculta>")
            continue
        if isinstance(med, tuple) and med[0] == "img":
            day = t.date()
            img_counter[day] = img_counter.get(day, -1) + 1
            fn = f"IMG-{day.strftime('%Y%m%d')}-WA{img_counter[day]:04d}.jpg"
            media.append((fn, med[1], t))
            lines.append(f"{ts} - {name}: {fn} (arquivo anexado)" + (f"\n{txt}" if txt else ""))
            continue
        text = txt
        if R("edit", gid, t, au).random() < 0.012:
            text += " <Mensagem editada>"
        lines.append(f"{ts} - {name}: {text}")
    path = os.path.join(folder, f"Conversa do WhatsApp com {folder_name}.txt")
    D.write_text(path, "\n".join(lines) + "\n")
    written = [path]
    for fn, kind, t in media:
        if sample and len(written) > 8:
            break
        if kind == "audio":
            p = os.path.join(folder, fn)
            D.write_bytes(p, voice_note((gid, fn)))
            written.append(p)
            continue
        im = make_image(kind, (gid, fn), oid, t)
        im.thumbnail((1600, 1600))
        p = os.path.join(folder, fn)
        D.write_bytes(p, fotos.jpeg_bytes(im, quality=58))
        written.append(p)
    return written, len(lines), [(gid, x[0]) for x in media]


def voice_note(seed):
    """A short voice message (Ogg/Opus, 16 kHz mono): pink noise shaped like speech. Bit-exact for a seed."""
    import subprocess
    import tempfile
    r = R("ptt", *seed)
    dur = r.choice([3, 4, 6, 8, 11, 15, 22, 34, 48])
    s = r.randint(1, 2 ** 31 - 1)
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "a.opus")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        f"anoisesrc=d={dur}:c=pink:r=16000:a=0.08:seed={s}", "-af",
                        f"tremolo=f={r.uniform(3.0, 5.5):.2f}:d=0.8,lowpass=f=3400", "-c:a", "libopus", "-b:a", "16k", "-ac", "1",
                        "-fflags", "+bitexact", "-flags:a", "+bitexact", "-map_metadata", "-1", out], check=True)
        return open(out, "rb").read()


def make_image(kind, seed, oid, t):
    if kind.startswith("paper-nf:"):
        _, num, forn = kind.split(":")
        f = FORN[forn]
        return fotos.paper(seed, [f"NF-e {num}", f"{f['nome_fantasia']}", "conferido", t.strftime("%d/%m")], title="CANHOTO / DANFE")
    if kind.startswith("paper:"):
        lines = kind[6:].split("|")
        return fotos.paper(seed, lines[1:], title=lines[0])
    if kind in ("ext", "ext-rain"):
        lv = {"OB-201": 20, "OB-202": 17, "OB-198": 15, "OB-203": 4, None: 18}[oid]
        from .obras import floors_done
        fd_, _ = floors_done(oid, t.strftime("%Y-%m")) if oid and oid != "OB-203" else (lv, lv)
        return fotos.exterior(seed, floors_done=fd_, floors_total=lv, rainy=kind == "ext-rain", crane=oid not in ("OB-198", "OB-203"))
    return fotos.interior(seed, kind=kind)


def run():
    docs = []
    counters = {"carlos": {}, "andre": {}, "patricia": {}}
    groups = GROUPS if not Out.sample else [GROUP_BY["g3"], GROUP_BY["g4"]]
    for g in groups:
        written, n, media = render(g[0], counters[g[3]], sample=Out.sample)
        docs.append({"grupo": g[2], "telefone": g[3], "linhas": n, "arquivos": written})
    return docs
