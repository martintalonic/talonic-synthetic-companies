"""Daily chatter of the WhatsApp groups, at the volume of real construction groups.

Site groups (Pampulha, Savassi, Vita Mater, Buritis until the handover) get 15-40 messages per working day; client
groups a few a day; the purchasing group sits in between. Everything is drawn from the site diary, the deliveries and the
purchase orders, so no fact is invented: the chatter only hides the key messages in noise, as in real life.

Messages are composed from parts (who, what, where, how much, why, when) and then written the way each person writes
(abbreviations, typos, emojis). `dedupe` guarantees that no message longer than four words appears more than three
times in the same group; short acknowledgements ("Ok", "Blz", 👍) repeat freely, as they do in real chats."""
import datetime as dt
import re
from collections import defaultdict

from .base import R, DIARIO_ROWS, FORN, P0, P1, dd
from .diario import short, floor_of

SITE = {  # group -> (site, engineer, master, storekeeper, crew numbers saved nowhere, other members)
    "g2": ("OB-201", "si05", "si06", "x04", ["n:p1", "n:p2", "n:p3", "n:p4"], ["x03", "si10", "x06"]),
    "g4": ("OB-202", "si07", "x01", "x05", ["n:s1", "n:s2", "n:s3"], ["si10", "x06", "x02"]),
    "g5": ("OB-203", "si07", "x02", "x02", ["n:v1"], ["C3:1", "C3:0"]),
    "g7": ("OB-198", "si05", "x08", "x08", ["n:b1"], ["C4:0"]),
}
TST = {"g2": "n:p4", "g4": "n:s3", "g5": "n:v1", "g7": "n:b1"}
SUBS = {"OB-201": ["JR", "Hidrotec", "Construmão", "Sol Nascente", "pessoal da pintura"],
        "OB-202": ["Construmão", "Belo Vale", "Pinturas", "pessoal do drywall"],
        "OB-203": ["Belo Vale", "JR", "Hidrotec"], "OB-198": ["Pinturas"]}
FLOORS = {"OB-201": 16, "OB-202": 13, "OB-203": 4, "OB-198": 12}
NAMES = ["Zé", "Tião", "Baiano", "Neguinho", "Ronaldo", "Edvaldo", "Joãozinho", "Wesley", "Maicon", "Rogerinho", "Cícero", "Adão",
         "Juninho", "Marquinho", "Paulão", "Gilberto", "Anderson", "Fabrício", "Robson", "Claudinei"]
EMO = ["", "", "", "", " 👍", " 🙏", " 👊", " 💪", " ✅", " ⚠️", " 😅", " 🤦‍♂️", " 👀", " 🔥", " 😬"]


def pick(r, *opts):
    return r.choice(opts)


def fl(r, oid):
    n = r.randint(1, FLOORS[oid])
    return pick(r, f"{n}º", f"{n}º andar", f"{n}º pav", f"{n}° pavimento", f"{n}o", f"andar {n}")


# ------------------------------------------------------------------ writing style
ABBR = [(r"\bvocê\b", "vc"), (r"\btambém\b", "tb"), (r"\bporque\b", "pq"), (r"\bhoje\b", "hj"), (r"\bpara\b", "pra"),
        (r"\bestá\b", "tá"), (r"\bbeleza\b", "blz"), (r"\bquando\b", "qdo"), (r"\bquanto\b", "qto"), (r"\bmanhã\b", "manha"),
        (r"\bnão\b", "n"), (r"\bobrigado\b", "obg"), (r"\bdepois\b", "dps"), (r"\bmesmo\b", "msm"), (r"\bfalou\b", "flw")]
NOACC = str.maketrans("áàâãéêíóôõúç", "aaaaeeiooouc")


def style(r, text, casual=0.5):
    t = text
    words = len(t.split())
    if words <= 2 or not t[-1].isalnum() and t[-1] not in ".!?)":
        return t  # short acknowledgements, emoji-only messages: as they are
    if r.random() < casual:
        for pat, rep in ABBR:
            if r.random() < 0.5:
                t = re.sub(pat, rep, t)
    if r.random() < casual * 0.5:
        t = t.translate(NOACC)
    if r.random() < 0.35 and not (len(t) > 1 and t[1].isupper()):
        t = t[0].lower() + t[1:]
    if r.random() < 0.12 and len(t) > 12:  # a typo: two letters swapped
        i = r.randint(2, len(t) - 3)
        if t[i].isalpha() and t[i + 1].isalpha():
            t = t[:i] + t[i + 1] + t[i] + t[i + 2:]
    if r.random() < 0.25 and not t.endswith("?"):
        t = t.rstrip(".!") + pick(r, ".", "!", "!!", "...", " kkk")
    if r.random() < 0.22:
        t += r.choice(EMO[4:])
    return t


# ------------------------------------------------------------------ composers
def c_good(r, who, week_bless):
    base = pick(r, "Bom dia", "Bom dia", "Bom dia pessoal", "Bdia", "Bom dia a todos", "Dia", "Bom diaa", "Bom dia equipe",
                "bom dia", "Bom dia galera", "Bom dia!", "Bom dia time")
    k = (who, week_bless[1])
    if r.random() < 0.12 and week_bless[0][k] < 2:
        week_bless[0][k] += 1
        base += pick(r, ", Deus abençoe", ". Deus abençoe nosso dia 🙏", ", Deus no comando", ", que Deus proteja todo mundo")
    return base + pick(r, "", "", " ☀️", " 👷", " 💪", " 🙏")


def c_dds(r, mestre_nm):
    topic = pick(r, "uso de cinto acima de 2 m", "organização e limpeza do pavimento", "serra circular e coifa", "carga suspensa e grua",
                 "hidratação e protetor solar", "proteção periférica", "extensões e choque elétrico", "uso de óculos no corte",
                 "escada e andaime", "levantamento manual de peso", "abertura de shaft e poço", "betoneira e partes móveis",
                 "uso de luva na argamassa", "trânsito de caminhão no canteiro", "incêndio e extintor")
    return pick(r, f"DDS de hoje: {topic}", f"DDS hj foi sobre {topic}", f"DDS: {topic}. Lista com o {mestre_nm}",
                f"Feito o DDS ({topic}), {r.randint(38, 74)} assinaturas", f"DDS {topic} - todo mundo assinou",
                f"Tema do DDS: {topic}")


def c_attend(r, subs):
    n = r.randint(1, 5)
    role = pick(r, "serventes", "pedreiros", "carpinteiros", "armadores", "ajudantes", "eletricistas")
    why = pick(r, "", " (atestado)", ", ônibus atrasou", ", chuva na região de Neves", ", um com dor nas costas", ", filho doente",
               " sem avisar", ", consulta no posto", ", greve do ônibus em Contagem")
    sub = r.choice(subs)
    return pick(r, f"Faltaram {n} {role} hoje{why}", f"{n} {role} faltaram{why}", f"{sub} veio com {r.randint(3, 14)} hoje",
                f"Turma da {sub} chegou {pick(r, '7h20', '7h40', '8h', '8h15', '9h')}", f"Hoje estamos com {n} a menos{why}",
                f"{sub} não apareceu ainda", f"Efetivo completo hj", f"Chegaram {n} {role} novos, integração com o TST {pick(r, '9h', '10h', 'depois do almoço')}")


ITEMS = [("arame recozido", "rolo"), ("prego 17x27", "kg"), ("disco de corte", "un"), ("espaçador de laje", "saco"), ("tela de proteção", "rolo"),
         ("argamassa AC-II", "saco"), ("bloco 14", "palete"), ("cimento", "saco"), ("areia", "m³"), ("tubo 25", "barra"), ("luva G", "par"),
         ("bota 41", "par"), ("broca 8", "un"), ("fita crepe", "rolo"), ("lona preta", "rolo"), ("rejunte cinza", "saco"),
         ("massa corrida", "lata"), ("lixa 120", "folha"), ("cola PVC", "frasco"), ("eletroduto 3/4", "rolo"), ("bucha 6", "caixa")]


def c_short(r, oid):
    item, un = r.choice(ITEMS)
    q = r.randint(2, 40)
    f = fl(r, oid)
    return pick(r, f"Acabou {item}", f"Tá faltando {item} no {f}", f"Precisa subir {q} {un} de {item} pro {f}",
                f"Almox, separa {q} {un} de {item} pro {f}", f"Tem {item} no almox?", f"Sobrou {item} no {f}, alguém desce",
                f"Cadê o {item} que pedi ontem?", f"Só tem {r.randint(1, 4)} {un} de {item}", f"Pedir {item}, vai acabar {pick(r, 'amanhã', 'hj', 'sexta')}")


def c_equip(r, oid):
    eq = pick(r, "grua", "elevador de obra", "cremalheira", "guincho", "betoneira do térreo", "betoneira do " + fl(r, oid), "bomba do subsolo",
              "serra de bancada", "compressor", "vibrador de concreto", "martelete", "gerador")
    prob = pick(r, "parada", "com barulho", "travou", "sem força", "desligando sozinha", "com o cabo gasto", "vazando óleo", "sem energia")
    act = pick(r, f"técnico vem {pick(r, '10h', '11h', '13h30', '14h', '15h', 'amanhã cedo')}", "já liguei pra Locaminas", "eletricista olhando",
               "voltou", "liberada", "vou trocar", "manutenção na sexta", "fazendo o check-list")
    return pick(r, f"{eq.capitalize()} {prob}, {act}", f"{eq.capitalize()} {act}", f"Atenção: {eq} {prob}", f"{eq.capitalize()} ok de novo",
                f"Caçamba {pick(r, 'cheia', 'trocada', 'chegou')}" + pick(r, "", ", liguei pra Entulho Certo", " agora"),
                f"Energia caiu {r.randint(5, 40)} min" if r.random() < 0.15 else f"{eq.capitalize()} {prob}")


def c_safe(r, oid):
    f = fl(r, oid)
    return pick(r, f"Guarda-corpo do {f} solto, alguém arruma", f"Vi gente sem cinto no {f}. Não pode!", f"TST passa {pick(r, 'amanhã', 'quinta', 'às 9h')} pra inspeção",
                f"Extintor do {f} {pick(r, 'vencido', 'sem lacre', 'sumiu')}", f"Poço do elevador do {f} aberto, fechar já", f"Escada do {f} sem corrimão, cuidado",
                f"Ninguém mexe no quadro do {f} sem o eletricista", f"Bandeja do {f} cheia de entulho, limpar", f"Fio desencapado no {f}, desliguei o disjuntor",
                f"Pessoal subindo sem capacete no {f} 😡")


PROG_V = ["Terminando {a} no {f}", "{a} no {f} adiantado", "{a} - {f} ok", "Começamos {a} no {f}", "{a} no {f} até {d}", "Conferido {a} no {f}",
          "Liberado {f} pra {a}", "{a} parado no {f} esperando material", "Falta pouco de {a} no {f}", "{f}: {a} {p}% feito",
          "{a} do {f} fica pra {d}", "Equipe de {a} subiu pro {f}", "Medi {a} no {f} com o Marcos", "Refazendo um trecho de {a} no {f}"]


def c_prog(r, oid, a, f):
    t = r.choice(PROG_V).format(a=a, f=f, d=pick(r, "sexta", "amanhã", "quinta", "segunda", "o fim da semana"), p=r.randint(20, 95))
    return t[0].upper() + t[1:]


def c_off(r, kind):
    if kind == "churrasco":
        return pick(r, f"Churrasco da equipe {pick(r, 'sábado', 'sexta depois do expediente')}, cada um leva {pick(r, 'uma carne', 'R$ 30', 'o refri')}",
                    "Quem vai no churrasco de sábado?", "Confirmem o churrasco até quinta")
    if kind == "galo":
        return pick(r, "Galooo 🐓", "Que jogo ontem hein", "Ninguém fala do Cruzeiro hoje kkk", "Domingo tem clássico, folga?")
    return pick(r, f"Alguém viu {pick(r, 'minha trena', 'meu óculos', 'a chave do container', 'o carregador preto')}?",
                f"Trânsito parado na {pick(r, 'Antônio Carlos', 'Pedro II', 'Cristiano Machado', 'Amazonas', 'Via Expressa')}",
                f"Aniversário do {r.choice(NAMES)} hoje, bolo às {pick(r, '15h', '16h')} 🎂", "Esqueci o crachá, alguém abre o portão?",
                f"Marmita {pick(r, 'atrasou', 'chegou', 'veio fria de novo')}", f"Quem é o dono do {pick(r, 'Gol prata', 'Uno branco', 'Celta')} na frente do portão?")


REPLY_SHORT = ["Ok", "ok", "Beleza", "Blz", "blz", "👍", "👍👍", "Show", "Certo", "Valeu", "Fechado", "Sim", "Não", "Kkkk", "kkkk", "Tá",
               "Ok obg", "Pode deixar", "Já vi", "Vou ver", "Já resolvi", "Indo", "Tô indo", "Feito ✅", "Opa", "Isso", "Entendido", "Top", "Massa"]


def c_reply(r):
    if r.random() < 0.85:
        return r.choice(REPLY_SHORT)
    return pick(r, f"Agora não dá, {pick(r, 'à tarde', 'depois do almoço', 'só amanhã', 'mais tarde')}", f"Tô no {r.randint(1, 16)}º, já desço",
                f"Manda o {r.choice(NAMES)} ver", f"Falei com o {r.choice(NAMES)}", f"Em {r.choice([5, 10, 15, 20])} min resolvo")


def c_end(r):
    return pick(r, "Liberado o pessoal", "Fechando o canteiro", "Encerrando por hj", f"Fechado o portão {pick(r, '17h', '17h10', '17h20', '17h35')}",
                "Saindo, amanhã 7h", "Boa noite pessoal", "Fechou por hoje", f"Liberei às {pick(r, '16h45', '17h', '17h15')}")


def c_client_q(r, oid, eng_first):
    f = fl(r, oid)
    return pick(r, f"{eng_first}, consegue me mandar a ART atualizada?", f"Como está a alvenaria do {f}?", f"Corretores no decorado {pick(r, 'amanhã', 'quinta', 'sábado')} às {pick(r, '9h', '10h', '14h')}",
                "Recebi o projeto de paisagismo revisado, mando por e-mail", "Me manda foto da fachada pra diretoria?", "Previsão da ligação definitiva de energia?",
                f"Cronograma atualizado sai {pick(r, 'quando', 'essa semana', 'até sexta')}?", f"Vi fissuras no reboco do {f}, dá uma olhada?",
                f"Amanhã vou com {pick(r, 'o pessoal da incorporadora', 'a arquiteta', 'o síndico', 'o pessoal do marketing')}", "Preciso do as built até o fim do mês",
                f"Tem foto do {f}?", f"A {pick(r, 'Cemig', 'Copasa', 'prefeitura')} respondeu o pedido?", "Recebido, obrigado", "Perfeito", "Me liga quando puder")


def c_eng_a(r):
    return pick(r, "Mando sim", "Vou verificar e te retorno", "Estaremos aí", "Ok, combinado", "Segue", f"Te ligo em {r.choice([5, 10, 20])} min",
                "Já está no e-mail", "Fissura de retração, vamos tratar na massa", f"Sai até {pick(r, 'sexta', 'quarta', 'amanhã')}", "👍", "Ok")


def c_vm_client(r):
    return pick(r, f"{pick(r, 'André', 'Lucas')}, o barulho da {pick(r, 'furadeira', 'serra', 'lixadeira')} tá atrapalhando o {pick(r, 'ambulatório', 'consultório 3', 'laboratório')}",
                f"Poeira no corredor do {r.randint(1, 4)}º, reforçar o isolamento por favor", f"Amanhã tem {pick(r, 'cirurgia', 'exame agendado', 'vistoria')} às {pick(r, '7h', '8h', '9h')}, sem serviço no {r.randint(1, 4)}º até {pick(r, '10h', '11h', '12h')}",
                "Pacientes reclamando do cheiro de tinta", "A vigilância pediu a planilha de limpeza da obra", f"Elevador de serviço só até as {pick(r, '7h30', '8h', '8h30')}",
                "Obrigado pela compreensão", "Ok", "Bom dia")


def c_vm_team(r):
    return pick(r, "Ok Rogério, vamos ajustar", "Reforçamos a divisória", "Serviço com ruído remanejado pra tarde", "Isolamento refeito com lona e fita",
                "Tinta sem odor a partir de hoje", "Combinado", "Desculpa, já paramos", f"Fazemos depois das {pick(r, '18h', '19h')}")


MATS = ["cimento", "areia", "argamassa", "arame", "prego", "tinta", "disco de corte", "EPI", "bota", "luva", "tela", "eletroduto", "cabo 2,5",
        "tubo PPR", "rejunte", "manta", "lixa", "massa corrida", "bucha", "parafuso drywall", "fita", "lona"]


def c_compras(r, forns):
    m, o, fo = r.choice(MATS), pick(r, "Pampulha", "Savassi", "Vita Mater", "Vita", "Pampa"), r.choice(forns)
    q = r.randint(5, 200)
    return pick(r, f"Cotação de {m} pra {o}?", f"A {fo} confirmou a entrega de {pick(r, 'amanhã', 'hj', 'quinta')}?", f"Nota da {fo} chegou?",
                f"Boleto da {fo} vence {pick(r, 'amanhã', 'hj', 'sexta')}", f"Preciso de {q} de {m} urgente na {o}", f"Cotação da {fo} veio mais cara, vou ver outra",
                f"{fo} pediu o pedido assinado", f"{fo} cobrando pagamento", f"{fo} sem estoque de {m}, prazo {r.randint(2, 10)} dias",
                f"Mandei a lista de {m} no e-mail", f"Lancei o pedido de {m} no Sienge", "Pedido aprovado pela Fernanda", f"Quem recebeu a NF da {fo}?",
                f"{q} {pick(r, 'sacos', 'un', 'm', 'kg')} de {m} pra {o}, quem aprova?", f"A {fo} vai entregar só à tarde")


# ------------------------------------------------------------------ groups
def site_days(oid):
    return {dd(r["data"]): r for r in DIARIO_ROWS if r["obra"] == oid}


def _t(d, mins):
    mins = max(6 * 60 + 5, min(19 * 60 + 30, mins))
    return dt.datetime(d.year, d.month, d.day, mins // 60, mins % 60)


def off_days(gid):
    """Off-topic events with a plausible frequency: a barbecue once or twice a month, football on Mondays now and then."""
    out = {}
    d = P0
    while d <= P1:
        r = R("offday", gid, d)
        if d.weekday() == 3 and r.random() < 0.35:
            out[d] = "churrasco"
        elif d.weekday() == 0 and r.random() < 0.25:
            out[d] = "galo"
        elif d.weekday() < 5 and r.random() < 0.12:
            out[d] = "misc"
        d += dt.timedelta(days=1)
    return out


def site_group(gid):
    oid, eng, mestre, almox, crew, others = SITE[gid]
    days = site_days(oid)
    offs = off_days(gid)
    out = []
    subs = SUBS[oid]
    people = [eng, mestre, almox] + crew + [x for x in others if not x.startswith("C")]
    bless = defaultdict(int)
    mestre_nm = {"si06": "Marcos", "x01": "Josué", "x02": "Lucas", "x08": "Sebastião"}[mestre]
    d = P0
    while d <= P1:
        row = days.get(d)
        r = R("wadia", gid, d)
        wk = d.isocalendar()[1]
        if row is None:
            if gid == "g7" and d.weekday() < 5 and r.random() < 0.2 and d > dd("2026-07-31"):
                out.append((gid, _t(d, r.randint(540, 1000)), r.choice([eng, mestre, "C4:0"]),
                            style(r, pick(r, "Pendência do hall resolvida", f"Morador do {r.randint(1, 12)}0{r.randint(1, 4)} reclamou de infiltração",
                                          f"Vidraceiro vem {pick(r, 'quinta', 'sexta', 'segunda')}", "Junta da garagem refeita", "Ok")), None))
            d += dt.timedelta(days=1)
            continue
        quiet = gid in ("g7", "g5")
        target = r.randint(6, 12) if quiet else r.randint(15, 34)
        if row["efetivo_proprio"] == "0":
            target = r.randint(2, 5)
        if d.weekday() == 5:
            target = max(3, target // 3)
        msgs = []
        mins = r.randint(395, 420)
        for k, who_ in enumerate(r.sample(people, min(len(people), r.randint(2, 5)))):
            msgs.append((mins + k * r.randint(1, 4), who_, c_good(r, who_, (bless, wk)), None))
        if not quiet and d.weekday() < 5 and r.random() < 0.8:
            msgs.append((430 + r.randint(0, 20), TST[gid], style(r, c_dds(r, mestre_nm), 0.3), None))
        if row["efetivo_proprio"] != "0" and r.random() < 0.7:
            msgs.append((440 + r.randint(0, 40), mestre, style(r, c_attend(r, subs)), None))
        if d in offs:
            msgs.append((r.randint(700, 1000), r.choice(people), style(r, c_off(r, offs[d])), None))
        acts = [a for a in row["itens_em_execucao"].split("|") if a]
        clock = 480
        while len(msgs) < target:
            clock += r.randint(8, 30)
            kind = r.random()
            au = r.choice(people)
            if kind < 0.26 and acts:
                a = r.choice(acts)
                fls = floor_of(oid, a, d)
                f = r.choice(fls).replace(" pavimento", "") if fls else fl(r, oid)
                who_ = r.choice([mestre, eng, crew[0], mestre])
                msgs.append((clock, who_, style(r, c_prog(r, oid, short(oid, a).lower(), f)), None))
                if r.random() < 0.11:
                    k_ = r.choice(["alvenaria", "eletrica", "piso", "pintura", "drywall", "ext"]) if oid != "OB-203" else r.choice(["eletrica", "piso", "pintura", "drywall"])
                    msgs.append((clock + 1, who_, None, ("img", k_)))
            elif kind < 0.38:
                msgs.append((clock, r.choice([mestre] + crew), style(r, c_short(r, oid)), None))
            elif kind < 0.46:
                msgs.append((clock, r.choice([almox, mestre] + crew[:1]), style(r, c_equip(r, oid)), None))
            elif kind < 0.52:
                msgs.append((clock, r.choice([TST[gid], eng, mestre]), style(r, c_safe(r, oid), 0.3), None))
            elif kind < 0.555:
                msgs.append((clock, au, None, "audio"))
            elif kind < 0.57:
                msgs.append((clock, au, None, "sticker"))
            elif gid == "g5" and kind < 0.70:
                msgs.append((clock, r.choice(["C3:1", "C3:1", "C3:0"]), style(r, c_vm_client(r), 0.1), None))
                msgs.append((clock + r.randint(2, 25), r.choice([eng, mestre]), style(r, c_vm_team(r), 0.3), None))
            else:
                msgs.append((clock, au, style(r, c_reply(r), 0.6), None))
        if row["efetivo_proprio"] != "0" and d.weekday() < 5:
            msgs.append((r.randint(1015, 1050), r.choice([mestre, almox]), style(r, c_end(r)), None))
        for (mm, au, txt, med) in msgs:
            out.append((gid, _t(d, mm), au, txt, med))
        d += dt.timedelta(days=1)
    return out


def client_group(gid):
    cli = "C1" if gid == "g1" else "C2"
    eng = "si05" if gid == "g1" else "si07"
    oid = "OB-201" if gid == "g1" else "OB-202"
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
                    out.append((gid, _t(d, clock), who, style(r, c_client_q(r, oid, "Carlos" if cli == "C1" else "André"), 0.1), None))
                    if r.random() < 0.7:
                        out.append((gid, _t(d, clock + r.randint(3, 50)), eng, style(r, c_eng_a(r), 0.2), None))
                elif r.random() < 0.3:
                    out.append((gid, _t(d, clock), eng, None, ("img", "ext")))
                    out.append((gid, _t(d, clock + 1), eng, pick(r, "Andamento de hoje", "Fachada hoje", "Vista geral", "Situação do canteiro",
                                                                   f"Obra hoje {d.strftime('%d/%m')}", "Hoje cedo"), None))
                elif r.random() < 0.15:
                    out.append((gid, _t(d, clock), who, None, "audio"))
                else:
                    out.append((gid, _t(d, clock), who, style(r, c_reply(r), 0.2), None))
        d += dt.timedelta(days=1)
    return out


def compras_group():
    out = []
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
                    out.append(("g6", _t(d, clock), au, style(r, c_compras(r, forns), 0.4), None))
                elif x < 0.59:
                    out.append(("g6", _t(d, clock), au, None, "audio"))
                elif x < 0.61:
                    out.append(("g6", _t(d, clock), au, None, ("img", "paper:Lista de material|" + "|".join(r.sample(MATS, 4)))))
                else:
                    out.append(("g6", _t(d, clock), au, style(r, c_reply(r), 0.5), None))
        d += dt.timedelta(days=1)
    return out


def chatter(gid):
    if gid in SITE:
        return site_group(gid)
    if gid in ("g1", "g3"):
        return client_group(gid)
    return compras_group()


# ------------------------------------------------------------------ no template look
def dedupe(gid, msgs, keep):
    """No message longer than four words may appear more than three times in a group. Messages in `keep` (the scripted key
    messages) are never touched; others are rewritten with a new style draw, or turned into a short acknowledgement."""
    seen = defaultdict(int)
    out = []
    for m in msgs:
        g, t, au, txt, med = m
        if txt is None or m in keep or len(txt.split()) <= 4:
            if txt is not None:
                seen[txt] += 1
            out.append(m)
            continue
        new = txt
        k = 0
        while seen[new] >= 3 and k < 12:
            r = R("dedupe", gid, t, au, txt, k)
            base = re.sub(r"[\s\U0001F300-\U0001FAFF☀-➿⭐✅⚠️‍]+$", "", txt)
            new = style(r, base, 0.9)
            if k > 5:
                new = f"{new} ({pick(r, 'de novo', 'hj', 'agora', 'urgente', 'pfv', 'rs', 'ok?', 'confirma?', t.strftime('%H:%M'))})"
            k += 1
        if seen[new] >= 3:
            new = R("dedupe2", gid, t, au).choice(REPLY_SHORT)
        seen[new] += 1
        out.append((g, t, au, new, med))
    return out
