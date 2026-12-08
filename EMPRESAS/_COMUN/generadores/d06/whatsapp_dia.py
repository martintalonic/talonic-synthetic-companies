"""Daily chatter of the WhatsApp groups, at the volume of real construction groups.

Site groups (Pampulha, Savassi, Vita Mater, Buritis until the handover) get 15-40 messages per working day: good
mornings, the daily safety talk, attendance, material running short, the hoist and the crane, deliveries, weather,
progress with photos, voice notes, end of the day. Client groups get a few messages a day; the purchasing group sits in
between. Everything is drawn from the site diary, the deliveries (NF-e) and the purchase orders, so no new fact is
invented: the chatter only hides the key messages in noise, as in real life."""
import datetime as dt

from .base import R, DIARIO_ROWS, NFE, PEDIDOS, FORN, OBRAS, P0, P1, dd, fd
from .diario import short, floor_of

SITE = {  # group -> (site, engineer, master, storekeeper, crew numbers saved nowhere, other members)
    "g2": ("OB-201", "si05", "si06", "x04", ["n:p1", "n:p2", "n:p3", "n:p4"], ["x03", "si10", "x06"]),
    "g4": ("OB-202", "si07", "x01", "x05", ["n:s1", "n:s2", "n:s3"], ["si10", "x06", "x02"]),
    "g5": ("OB-203", "si07", "x02", "x02", ["n:v1"], ["C3:1", "C3:0"]),
    "g7": ("OB-198", "si05", "x08", "x08", ["n:b1"], ["C4:0"]),
}
TST = {"g2": "n:p4", "g4": "n:s3", "g5": "n:v1", "g7": "n:b1"}

GOOD = ["Bom dia", "Bom dia pessoal", "Bom dia!", "Bdia", "Bom dia a todos", "Bom dia equipe 💪", "Dia", "Bom dia, Deus abençoe o dia de todos 🙏"]
DDS = ["DDS de hoje: uso de cinto de segurança acima de 2 m. Assinem a lista com o {m}", "DDS: organização e limpeza do pavimento. Ninguém sobe sem capacete",
       "DDS de hoje foi sobre a serra circular. Coifa sempre no lugar", "DDS: carga suspensa, ninguém passa embaixo da grua", "DDS sobre hidratação, tá muito sol",
       "DDS: proteção periférica. Guarda-corpo retirado tem que voltar no mesmo dia", "DDS de choque elétrico, extensão emendada não entra na obra"]
ATTEND = ["Faltaram {n} serventes hoje", "{n} pedreiros faltaram, ônibus atrasou", "Hoje estamos com {n} a menos, dois de atestado",
          "Turma completa hoje", "O pessoal da {sub} chegou 8h", "{sub} não apareceu ainda", "Pessoal da {sub} com {n} hoje"]
SHORT = ["Acabou o arame recozido", "Precisa subir mais bloco pro {f}", "Cleiton, separa 20 sacos de argamassa pro {f}", "Tem disco de corte no almox?",
         "Falta prego 17x27", "Betoneira do térreo parou de novo", "Alguém pegou a furadeira de impacto do almoxarifado?", "Precisamos de mais 2 carrinhos de mão",
         "Acabou a tela de proteção", "Faltou espaçador pra laje", "Precisa trocar a lâmina da serra", "Mangueira do nível furou", "Cadê a chave do container?"]
EQUIP = ["Grua parada 30 min pra manutenção", "Elevador de obra liberado", "Elevador cremalheira com problema, técnico vem às 14h", "Grua voltou",
         "Guincho do 3º com barulho estranho", "Caçamba cheia, liguei pra trocar", "Trocaram a caçamba", "Bomba d'água do subsolo desligou", "Energia caiu 10 min"]
SAFE = ["Pessoal, guarda-corpo do {f} tá solto, alguém arruma por favor", "Vi gente sem cinto na fachada. Não pode!", "Técnico de segurança passa amanhã às 9h",
        "Extintor do {f} vencido, troquei", "Fecharam a abertura do poço do elevador no {f}?", "Ninguém mexe no quadro provisório sem o eletricista",
        "Atenção com a escada do {f}, sem corrimão ainda"]
PROG = ["{a} no {f} adiantado", "Terminando {a} no {f}", "{a} - {f} concluído", "Começamos {a} no {f}", "{a} no {f} até sexta",
        "Conferido {a} no {f}", "Liberado o {f} pra {a}", "{a} parado no {f} esperando material"]
END = ["Liberado o pessoal", "Fechando o canteiro", "Encerrando por hoje", "Saindo agora, amanhã 7h", "Boa noite pessoal", "Fechado o portão 17h20"]
REPLY = ["Ok", "Beleza", "👍", "Show", "Blz", "Combinado", "Certo", "Valeu", "Fechado", "👍👍", "Ok, já vou ver", "Tô indo aí", "Deixa comigo",
         "Já resolvi", "Pode deixar", "Entendido", "Ok obrigado", "Tá bom", "Vou ver", "Agora não dá, à tarde", "Sim", "Não", "Kkkk", "Sim senhor"]
OFF = ["Alguém sabe se a Antônio Carlos tá liberada?", "Quem vai no churrasco sábado?", "Achei um carregador no container", "Alguém viu minha trena?",
       "Galo ganhou ontem 🐓", "Quem pediu marmita extra?", "Hoje tem bolo do aniversário do {n}", "Trânsito parado na Pedro II", "Esqueci o crachá, alguém abre o portão?"]
CLIENT_Q = ["Carlos, consegue me mandar a ART atualizada?", "Bom dia, como está a alvenaria do {f}?", "Os corretores vão levar cliente no decorado amanhã às 10h",
            "Recebi o projeto de paisagismo revisado, mando por e-mail", "Me manda foto da fachada pra apresentação da diretoria?",
            "Tem previsão da ligação definitiva de energia?", "O cronograma atualizado sai quando?", "Vi umas fissuras no reboco do {f}, dá uma olhada?",
            "Amanhã vou com o pessoal da incorporadora", "Preciso do as built das instalações até o fim do mês", "Ok, obrigado",
            "Bom dia", "Recebido", "Perfeito", "Me liga quando puder"]
ENG_A = ["Mando sim", "Vou verificar e te retorno", "Estaremos aí", "Ok, combinado", "Segue", "Te ligo em 10 min", "Já está no e-mail",
         "Fissura de retração, vamos tratar na massa", "Sai até sexta"]
VM_CLIENT = ["André, o barulho da furadeira tá atrapalhando o ambulatório. Dá pra concentrar depois das 18h?", "Lucas, a poeira chegou no corredor do 2º, por favor reforçar o isolamento",
             "Amanhã tem cirurgia às 7h, sem serviço no 1º até 11h", "Os pacientes estão reclamando do cheiro de tinta", "Obrigado pela compreensão", "Ok", "Bom dia",
             "A vigilância pediu a planilha de limpeza da obra", "Pode usar o elevador de serviço só até as 8h"]
VM_TEAM = ["Ok Rogério, vamos ajustar", "Reforçamos a divisória do corredor", "Serviço com ruído remanejado pra tarde", "Isolamento refeito com lona e fita",
           "Pintura com tinta sem odor a partir de hoje", "Combinado"]
COMPRAS = ["Tati, cotação de {m} pra {o}?", "Patrícia, a {forn} confirmou a entrega de amanhã?", "Nota da {forn} chegou?", "Boleto da {forn} venceu ontem, já pagaram?",
           "Preciso de {m} urgente na {o}", "Cotação da {forn} veio mais cara, vou ver outra", "Fornecedor pediu o pedido assinado", "Juliana, a {forn} cobrando o pagamento",
           "{forn} sem estoque, prazo de 5 dias", "Mandei a lista no e-mail", "Já lancei no Sienge", "Pedido aprovado pela Fernanda", "Quem recebeu a NF da {forn}?"]
MATS = ["cimento", "areia", "argamassa", "arame", "prego", "tinta", "disco de corte", "EPI", "bota", "luva", "tela", "eletroduto", "cabo 2,5", "tubo PPR", "rejunte"]


def site_days(oid):
    return {dd(r["data"]): r for r in DIARIO_ROWS if r["obra"] == oid}


def _t(d, mins):
    mins = max(6 * 60 + 5, min(19 * 60 + 30, mins))
    return dt.datetime(d.year, d.month, d.day, mins // 60, mins % 60)


def site_group(gid):
    oid, eng, mestre, almox, crew, others = SITE[gid]
    days = site_days(oid)
    out = []
    flr = {"OB-201": 16, "OB-202": 13, "OB-203": 4, "OB-198": 12}[oid]
    subs = {"OB-201": ["JR", "Hidrotec", "Construmão", "Sol Nascente"], "OB-202": ["Construmão", "Belo Vale", "Pinturas"],
            "OB-203": ["Belo Vale", "JR", "Hidrotec"], "OB-198": ["Pinturas"]}[oid]
    people = [eng, mestre, almox] + crew + [x for x in others if not x.startswith("C")]
    d = P0
    while d <= P1:
        row = days.get(d)
        r = R("wadia", gid, d)
        if row is None:
            if gid == "g7" and d.weekday() < 5 and r.random() < 0.2 and d > dd("2026-07-31"):
                out.append((gid, _t(d, r.randint(540, 1000)), r.choice([eng, mestre, "C4:0"]),
                            r.choice(["Pendência do hall resolvida", "Morador do 402 reclamou de infiltração na varanda", "Vidraceiro vem quinta", "Ok"]), None))
            d += dt.timedelta(days=1)
            continue
        quiet = gid == "g7" or gid == "g5"
        target = r.randint(6, 12) if quiet else r.randint(15, 34)
        if row["efetivo_proprio"] == "0":
            target = r.randint(2, 5)
        if d.weekday() == 5:
            target = max(3, target // 3)
        mins = r.randint(395, 420)
        msgs = []
        for k, who_ in enumerate(r.sample(people, min(len(people), r.randint(2, 5)))):
            msgs.append((mins + k * r.randint(1, 4), who_, r.choice(GOOD), None))
        if not quiet and d.weekday() < 5 and r.random() < 0.8:
            msgs.append((430 + r.randint(0, 20), TST[gid], r.choice(DDS).format(m=r.choice(["Marcos", "Josué", "mestre"])), None))
        if row["efetivo_proprio"] != "0" and r.random() < 0.7:
            msgs.append((440 + r.randint(0, 40), mestre, r.choice(ATTEND).format(n=r.randint(1, 4), sub=r.choice(subs)), None))
        acts = [a for a in row["itens_em_execucao"].split("|") if a]
        clock = 480
        while len(msgs) < target:
            clock += r.randint(8, 30)
            kind = r.random()
            f = f"{r.randint(1, flr)}º"
            au = r.choice(people)
            if kind < 0.24 and acts:
                a = r.choice(acts)
                fl = floor_of(oid, a, d)
                fname = r.choice(fl).replace(" pavimento", "") if fl else f
                msgs.append((clock, r.choice([mestre, eng, crew[0], mestre]), r.choice(PROG).format(a=short(oid, a).lower(), f=fname), None))
                if r.random() < 0.11:
                    kindimg = r.choice(["alvenaria", "eletrica", "piso", "pintura", "drywall", "ext"]) if oid != "OB-203" else r.choice(["eletrica", "piso", "pintura", "drywall"])
                    msgs.append((clock + 1, mestre, None, ("img", kindimg)))
            elif kind < 0.36:
                msgs.append((clock, r.choice([mestre] + crew), r.choice(SHORT).format(f=f), None))
            elif kind < 0.44:
                msgs.append((clock, r.choice([almox, mestre] + crew[:1]), r.choice(EQUIP), None))
            elif kind < 0.50:
                msgs.append((clock, r.choice([TST[gid], eng, mestre]), r.choice(SAFE).format(f=f), None))
            elif kind < 0.535:
                msgs.append((clock, au, None, "audio"))
            elif kind < 0.61:
                msgs.append((clock, au, r.choice(OFF).format(n=r.choice(["Valdir", "Josué", "Cleiton", "Reginaldo"])), None))
            elif kind < 0.63:
                msgs.append((clock, au, None, "sticker"))
            elif gid == "g5" and kind < 0.75:
                msgs.append((clock, r.choice(["C3:1", "C3:1", "C3:0"]), r.choice(VM_CLIENT), None))
                msgs.append((clock + r.randint(2, 25), r.choice([eng, mestre]), r.choice(VM_TEAM), None))
            else:
                msgs.append((clock, au, r.choice(REPLY), None))
        if row["efetivo_proprio"] != "0" and d.weekday() < 5:
            msgs.append((r.randint(1015, 1050), r.choice([mestre, almox]), r.choice(END), None))
        for (mm, au, txt, med) in msgs:
            out.append((gid, _t(d, mm), au, txt, med))
        d += dt.timedelta(days=1)
    return out


def client_group(gid):
    cli = "C1" if gid == "g1" else "C2"
    eng = "si05" if gid == "g1" else "si07"
    oid = "OB-201" if gid == "g1" else "OB-202"
    flr = 16 if gid == "g1" else 13
    out = []
    d = P0
    while d <= P1:
        r = R("wacli", gid, d)
        if d.weekday() < 5:
            n = r.choice([0, 1, 2, 2, 3, 4, 5])
            clock = r.randint(470, 560)
            for k in range(n):
                clock += r.randint(15, 120)
                who = r.choice([f"{cli}:0", f"{cli}:0", f"{cli}:1", eng, eng, "si04", "si10"])
                if who.startswith("C"):
                    out.append((gid, _t(d, clock), who, r.choice(CLIENT_Q).format(f=f"{r.randint(1, flr)}º"), None))
                    if r.random() < 0.7:
                        out.append((gid, _t(d, clock + r.randint(3, 50)), eng, r.choice(ENG_A), None))
                elif r.random() < 0.3:
                    out.append((gid, _t(d, clock), eng, None, ("img", "ext")))
                    out.append((gid, _t(d, clock + 1), eng, r.choice(["Andamento de hoje", "Fachada hoje", "Vista geral", "Situação do canteiro"]), None))
                elif r.random() < 0.15:
                    out.append((gid, _t(d, clock), who, None, "audio"))
                else:
                    out.append((gid, _t(d, clock), who, r.choice(REPLY[:12] + ["Bom dia", "Boa tarde"]), None))
        d += dt.timedelta(days=1)
    return out


def compras_group():
    out = []
    obras = ["Pampulha", "Savassi", "Vita Mater"]
    forns = [f["nome_fantasia"] for f in FORN.values() if f["tipo"] == "material"]
    people = ["si08", "x06", "si05", "si07", "si06", "x01", "x04", "x05", "si03", "x02"]
    d = P0
    while d <= P1:
        r = R("wacomp", d)
        if d.weekday() < 5:
            clock = r.randint(430, 470)
            for k in range(r.randint(6, 16)):
                clock += r.randint(10, 45)
                au = r.choice(people)
                x = r.random()
                if x < 0.55:
                    out.append(("g6", _t(d, clock), au, r.choice(COMPRAS).format(m=r.choice(MATS), o=r.choice(obras), forn=r.choice(forns)), None))
                elif x < 0.59:
                    out.append(("g6", _t(d, clock), au, None, "audio"))
                elif x < 0.61:
                    out.append(("g6", _t(d, clock), au, None, ("img", "paper:Lista de material|" + "|".join(r.sample(MATS, 4)))))
                else:
                    out.append(("g6", _t(d, clock), au, r.choice(REPLY), None))
        d += dt.timedelta(days=1)
    return out


def chatter(gid):
    if gid in SITE:
        return site_group(gid)
    if gid in ("g1", "g3"):
        return client_group(gid)
    return compras_group()
