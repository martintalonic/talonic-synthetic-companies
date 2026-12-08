#!/usr/bin/env python3
"""Ground truth for 06 Construtora Serra do Ipê Ltda. (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 06 .../_CONTROL/verdad. Deterministic (fixed seed), standard library only.
Usage: python3 _COMUN/generadores/verdad_06_serra_do_ipe.py [EMPRESAS_ROOT]

Money is BRL. The data period is a parameter (PERIOD_START, PERIOD_END); the measurement model runs from the start of
each contract, so the accumulated quantities on the first boletim of the period are consistent with the history.
"""
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import D, TD, money, months, month_end, add_months, is_bd, next_bd, write_csv, write_json, default_root

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
OUT = os.path.join(ROOT, "06 Construtora Serra do Ipe - Brasil", "_CONTROL", "verdad")
SEED = 6060
rng = random.Random(SEED)

PERIOD_START = (2026, 6)
PERIOD_END = (2026, 11)
PMONTHS = months(*PERIOD_START, *PERIOD_END)
P0 = D(*PERIOD_START, 1)
P1 = month_end(*PERIOD_END)
TODAY = D(2026, 12, 7)
ZERO = Decimal("0")
Q2 = Decimal("0.01")
ISS_RATE = Decimal("0.03")
INSS_RATE = Decimal("0.11")
CAUCAO = Decimal("0.05")


def r2(x):
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


def rq(x, unit):
    """Quantity rounding by unit: whole units for un/pto/cj/vb-like, 2 decimals otherwise."""
    if unit in ("un", "pto", "cj"):
        return Decimal(int(Decimal(str(x)).quantize(Decimal("1"), ROUND_HALF_UP)))
    return Decimal(str(x)).quantize(Q2, ROUND_HALF_UP)


def R(*k):
    return random.Random("|".join(map(str, (SEED,) + k)))


# ---------------------------------------------------------------- calendar (Brazil, Minas Gerais, Belo Horizonte)
HOL = {D(*x) for x in [
    (2024, 1, 1), (2024, 2, 12), (2024, 2, 13), (2024, 3, 29), (2024, 4, 21), (2024, 5, 1), (2024, 5, 30),
    (2024, 8, 15), (2024, 9, 7), (2024, 10, 12), (2024, 11, 2), (2024, 11, 15), (2024, 11, 20), (2024, 12, 8),
    (2024, 12, 25),
    (2025, 1, 1), (2025, 3, 3), (2025, 3, 4), (2025, 4, 18), (2025, 4, 21), (2025, 5, 1), (2025, 6, 19),
    (2025, 8, 15), (2025, 9, 7), (2025, 10, 12), (2025, 11, 2), (2025, 11, 15), (2025, 11, 20), (2025, 12, 8),
    (2025, 12, 25),
    (2026, 1, 1), (2026, 2, 16), (2026, 2, 17), (2026, 4, 3), (2026, 4, 21), (2026, 5, 1), (2026, 6, 4),
    (2026, 8, 15), (2026, 9, 7), (2026, 10, 12), (2026, 11, 2), (2026, 11, 15), (2026, 11, 20), (2026, 12, 8),
    (2026, 12, 25)]}


def bd(d):
    return is_bd(d, HOL)


def nbd(d):
    return next_bd(d, HOL)


def add_bd(d, n):
    while n > 0:
        d += TD(days=1)
        if bd(d):
            n -= 1
    return d


def prev_bd(d):
    while not bd(d):
        d -= TD(days=1)
    return d


def nth_bd(y, m, n):
    d, k = D(y, m, 1), 0
    while True:
        if bd(d):
            k += 1
            if k == n:
                return d
        d += TD(days=1)


def last_bd(y, m):
    return prev_bd(month_end(y, m))


def ym(d):
    return f"{d.year}-{d.month:02d}"


# ---------------------------------------------------------------- identifiers (fictional, valid check digits)
def cnpj_dv(base12):
    def dv(s, w):
        r = sum(int(a) * b for a, b in zip(s, w)) % 11
        return "0" if r < 2 else str(11 - r)
    d1 = dv(base12, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    d2 = dv(base12 + d1, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    return base12 + d1 + d2


def cnpj(r, filial="0001"):
    s = cnpj_dv(f"{r.randint(10, 99)}{r.randint(100000, 999999)}{filial}")
    return f"{s[:2]}.{s[2:5]}.{s[5:8]}/{s[8:12]}-{s[12:]}"


def cpf(r):
    b = [r.randint(0, 9) for _ in range(9)]
    s1 = sum(x * w for x, w in zip(b, range(10, 1, -1))) % 11
    d1 = 0 if s1 < 2 else 11 - s1
    s2 = sum(x * w for x, w in zip(b + [d1], range(11, 1, -1))) % 11
    d2 = 0 if s2 < 2 else 11 - s2
    s = "".join(map(str, b + [d1, d2]))
    return f"{s[:3]}.{s[3:6]}.{s[6:9]}-{s[9:]}"


def digits(s):
    return "".join(ch for ch in s if ch.isdigit())


def mod11_nfe(s):
    """Check digit of the 43-digit NF-e access key (weights 2..9 from the right)."""
    w, t = 2, 0
    for ch in reversed(s):
        t += int(ch) * w
        w = 2 if w == 9 else w + 1
    r = t % 11
    return "0" if r in (0, 1) else str(11 - r)


def chave_nfe(d, cnpj_emit, serie, nnf, r):
    body = f"31{d.year % 100:02d}{d.month:02d}{digits(cnpj_emit)}55{serie:03d}{nnf:09d}1{r.randint(10000000, 99999999)}"
    return body + mod11_nfe(body)


BH_IBGE = "3106200"


def chave_nfse(d, cnpj_emit, nnfse, r):
    """National NFS-e access key: municipality (7) + environment (1) + registration type (1) + CNPJ (14) +
    number (13) + year/month (4) + random (9) + check digit (1) = 50 digits."""
    body = f"{BH_IBGE}12{digits(cnpj_emit)}{nnfse:013d}{d.year % 100:02d}{d.month:02d}{r.randint(100000000, 999999999)}"
    return body + mod11_nfe(body)


def im_bh(r):
    n = f"{r.randint(1000000, 9999999)}"
    return f"{n[0]}.{n[1:4]}.{n[4:7]}/{r.randint(1, 3):03d}-{r.randint(0, 9)}"


def ie_mg(r):
    return f"{r.randint(100, 999)}.{r.randint(100000, 999999)}.{r.randint(10, 99):02d}-{r.randint(10, 99):02d}"


# ---------------------------------------------------------------- the company
CO_RNG = R("empresa")
EMPRESA = {
    "razao_social": "Construtora Serra do Ipê Ltda.",
    "nome_fantasia": "Serra do Ipê Construtora",
    "cnpj": cnpj(CO_RNG),
    "inscricao_municipal": im_bh(CO_RNG),
    "inscricao_estadual": "Isento",
    "regime_tributario": "Lucro Presumido",
    "cnae": "4120-4/00 Construção de edifícios",
    "endereco": "Rua Professor Antônio Aleixo, 755, sala 902, Lourdes",
    "cidade": "Belo Horizonte", "uf": "MG", "cep": "30180-150", "municipio_ibge": BH_IBGE,
    "telefone": "(31) 3291-4470",
    "fundacao": 2004,
    "socios": ["Ricardo Almeida (70%)", "Helena Almeida (30%, sócia sem função executiva)"],
    "email_domain": "construtoraserradoipe.com.br",
    "banco": {"nome": "Banco Inconfidência S.A.", "codigo": "739", "agencia": "0412-7", "conta": "18233-5",
              "pix": "CNPJ"},
    "empregados": 150,
    "iss_aliquota": "3.00",
    "inss_desoneracao": "Não optante pela CPRB: contribuição patronal sobre a folha; retenção de 11% nas notas sujeitas",
    "data_period": [str(P0), str(P1)],
    "export_date": str(TODAY),
}
CO_CNPJ = EMPRESA["cnpj"]

PEOPLE = {  # org-chart ids
    "si01": "Ricardo Almeida", "si02": "Fernanda Costa", "si03": "Juliana Rocha", "si04": "Eduardo Martins",
    "si05": "Carlos Pereira", "si06": "Marcos Silva", "si07": "André Souza", "si08": "Patrícia Lima",
    "si09": "Gustavo Ribeiro", "si10": "Aline Carvalho", "si11": "Renata Gomes", "si12": "Rafael Barbosa",
    "si13": "Beatriz Araújo"}
# Unnamed team members who appear in WhatsApp, the site diary and email (not in the org chart).
EXTRA_PEOPLE = [
    {"id": "x01", "nome": "Josué Ferreira", "funcao": "Mestre de obras (Comercial Savassi)", "equipe": "si07"},
    {"id": "x02", "nome": "Lucas Teixeira", "funcao": "Engenheiro júnior, residente na reforma Vita Mater", "equipe": "si07"},
    {"id": "x03", "nome": "Valdir Santos", "funcao": "Encarregado de estrutura (Pampulha)", "equipe": "si05"},
    {"id": "x04", "nome": "Cleiton Moura", "funcao": "Almoxarife (Pampulha)", "equipe": "si05"},
    {"id": "x05", "nome": "Reginaldo Alves", "funcao": "Almoxarife (Savassi)", "equipe": "si07"},
    {"id": "x06", "nome": "Tatiane Freitas", "funcao": "Compradora (suprimentos)", "equipe": "si08"},
    {"id": "x07", "nome": "Diego Nascimento", "funcao": "Auxiliar financeiro (contas a pagar)", "equipe": "si03"},
    {"id": "x08", "nome": "Sebastião Rocha", "funcao": "Mestre de obras (Residencial Buritis, até ago/2026)", "equipe": "si05"},
    {"id": "x09", "nome": "Priscila Duarte", "funcao": "Técnica de medições", "equipe": "si10"},
]

# ---------------------------------------------------------------- clients and sites
CLIENTES = []
for code, razao, fantasia, grupo, ender, cep, pagador, sienge in [
    ("C1", "Lagoa Serena Empreendimentos Imobiliários SPE Ltda.", "Lagoa Serena", "Grupo Orvalho Incorporações",
     "Avenida Otacílio Negrão de Lima, 4120, sala 3, São Luiz", "31365-450", "ORVALHO INCORPORACOES LTDA", 87),
    ("C2", "Mantiqueira Office Empreendimentos Ltda.", "Mantiqueira Office", "Mantiqueira Participações",
     "Rua Pernambuco, 1322, 4º andar, Savassi", "30130-151", "MANTIQUEIRA OFFICE EMPREEND", 92),
    ("C3", "Clínica Vita Mater Ltda.", "Vita Mater", "",
     "Rua Domingos Vieira, 318, Santa Efigênia", "30150-240", "CLINICA VITA MATER LTDA", 104),
    ("C4", "Alto Buritis Empreendimentos SPE Ltda.", "Alto Buritis", "Ventura Incorporadora",
     "Avenida Professor Mário Werneck, 2170, Buritis", "30575-180", "ALTO BURITIS EMPREEND SPE", 61)]:
    rr = R("cli", code)
    CLIENTES.append({"code": code, "razao_social": razao, "nome_fantasia": fantasia, "grupo": grupo,
                     "cnpj": cnpj(rr), "inscricao_municipal": im_bh(rr), "endereco": ender, "cep": cep,
                     "cidade": "Belo Horizonte", "uf": "MG", "sienge_codigo": sienge,
                     "sienge_nome": razao.upper().replace("EMPREENDIMENTOS IMOBILIÁRIOS", "EMPREEND. IMOB.")
                     .replace("EMPREENDIMENTOS", "EMPREEND.").replace("Í", "I").replace("Á", "A"),
                     "pagador_extrato": pagador})
CLI = {c["code"]: c for c in CLIENTES}
CLI["C1"]["pagador_cnpj"] = cnpj(R("orvalho"))  # the group's holding pays for the SPE
for c in ("C2", "C3", "C4"):
    CLI[c]["pagador_cnpj"] = CLI[c]["cnpj"]
CLIENT_PEOPLE = {
    "C1": [("Mônica Andrade", "Engenheira fiscal da obra (Lagoa Serena / Grupo Orvalho)", "monica.andrade@grupoorvalho.com.br"),
           ("Heitor Campos", "Diretor de incorporação (Grupo Orvalho)", "heitor.campos@grupoorvalho.com.br"),
           ("Sandra Pacheco", "Contas a pagar (Grupo Orvalho)", "financeiro@grupoorvalho.com.br")],
    "C2": [("Thiago Rezende", "Gerente de projetos (Mantiqueira Office)", "thiago.rezende@mantiqueiraoffice.com.br"),
           ("Laura Vasconcelos", "Arquiteta coordenadora (Mantiqueira Office)", "laura@mantiqueiraoffice.com.br"),
           ("Otávio Lins", "Controladoria (Mantiqueira Office)", "controladoria@mantiqueiraoffice.com.br")],
    "C3": [("Dra. Cecília Prado", "Diretora clínica (Vita Mater)", "cecilia.prado@vitamater.med.br"),
           ("Rogério Paiva", "Administrador (Vita Mater)", "adm@vitamater.med.br")],
    "C4": [("Paulo Ventura", "Diretor (Ventura Incorporadora)", "paulo@venturaincorporadora.com.br"),
           ("Kátia Mendes", "Financeiro (Ventura Incorporadora)", "financeiro@venturaincorporadora.com.br")],
}

OBRAS = [
    {"id": "OB-198", "nome": "Residencial Alto Buritis", "apelidos": "Buritis|Alto Buritis|obra do Buritis",
     "cliente": "C4", "endereco": "Rua Engenheiro Alberto Pontes, 560, Buritis", "cep": "30575-850",
     "contrato": "CT-2024-007", "assinatura": D(2024, 4, 15), "inicio": (2024, 5), "meses": 27,
     "valor": Decimal("18940000.00"), "tipo": "Empreitada global (mão de obra e materiais)", "materiais_pct": Decimal("0.42"),
     "inss": False, "caucao": True, "reajuste_base": (2024, 4), "engenheiro": "si05", "mestre": "x08",
     "sienge_obra": 9, "niveis": 15, "descricao": "Edifício residencial, 12 pavimentos-tipo, 48 apartamentos, 2 subsolos"},
    {"id": "OB-201", "nome": "Residencial Mirante da Pampulha", "apelidos": "Pampulha|Mirante|obra da Pampulha",
     "cliente": "C1", "endereco": "Rua Ministro Guimarães, 915, São Luiz (Pampulha)", "cep": "31270-520",
     "contrato": "CT-2025-002", "assinatura": D(2025, 2, 20), "inicio": (2025, 3), "meses": 24,
     "valor": Decimal("36480000.00"), "tipo": "Empreitada global (mão de obra e materiais)", "materiais_pct": Decimal("0.42"),
     "inss": False, "caucao": True, "reajuste_base": (2025, 2), "engenheiro": "si05", "mestre": "si06",
     "sienge_obra": 12, "niveis": 20, "descricao": "Edifício residencial, 16 pavimentos-tipo, 64 apartamentos, 2 subsolos, cobertura com lazer"},
    {"id": "OB-202", "nome": "Edifício Savassi Corporate", "apelidos": "Savassi|Comercial Savassi|Savassi Corporate",
     "cliente": "C2", "endereco": "Rua Pernambuco, 1480, Savassi", "cep": "30130-155",
     "contrato": "CT-2025-011", "assinatura": D(2025, 8, 18), "inicio": (2025, 9), "meses": 18,
     "valor": Decimal("21360000.00"), "tipo": "Empreitada parcial (estrutura, vedações, revestimentos e acabamentos, com materiais)",
     "materiais_pct": Decimal("0.45"), "inss": True, "caucao": True, "reajuste_base": (2025, 8), "engenheiro": "si07",
     "mestre": "x01", "sienge_obra": 14, "niveis": 17, "descricao": "Edifício comercial, 13 pavimentos de salas, 2 subsolos de garagem"},
    {"id": "OB-203", "nome": "Reforma Clínica Vita Mater", "apelidos": "Vita Mater|Clínica|reforma da clínica",
     "cliente": "C3", "endereco": "Rua Domingos Vieira, 318, Santa Efigênia", "cep": "30150-240",
     "contrato": "CT-2026-004", "assinatura": D(2026, 5, 12), "inicio": (2026, 6), "meses": 6,
     "valor": Decimal("2140000.00"), "tipo": "Empreitada global (mão de obra e materiais)", "materiais_pct": Decimal("0.40"),
     "inss": False, "caucao": False, "reajuste_base": None, "engenheiro": "si07", "mestre": "x02",
     "sienge_obra": 17, "niveis": 4, "descricao": "Reforma e retrofit de clínica em funcionamento, 4 pavimentos"},
]
OB = {o["id"]: o for o in OBRAS}
INSS_MO_PCT = Decimal("0.55")  # Savassi: labour share stated in the contract (materials 45%)

# ---------------------------------------------------------------- INCC (fictional monthly series)
INCC = {}
v = Decimal("1098.412")
for (y, m) in months(2024, 1, 2026, 11):
    INCC[(y, m)] = v
    step = Decimal(str(R("incc", y, m).uniform(0.0012, 0.0058)))
    if m in (5, 6):  # the yearly collective-bargaining jump in labour costs
        step += Decimal("0.0060")
    v = (v * (1 + step)).quantize(Decimal("0.001"), ROUND_HALF_UP)


def reajuste_factor(o, y, m):
    """Annual INCC adjustment, applied from the anniversary of the base month."""
    if not o["reajuste_base"]:
        return Decimal("1")
    by, bm = o["reajuste_base"]
    k = ((y * 12 + m) - (by * 12 + bm) - 1) // 12  # full years elapsed since base month (anniversary month = +12)
    if k < 1:
        return Decimal("1")
    ay, am = add_months(by, bm, 12 * k)
    return (INCC[(ay, am)] / INCC[(by, bm)]).quantize(Decimal("0.000001"), ROUND_HALF_UP)


# ---------------------------------------------------------------- budget items (planilha contratual)
# (item, etapa, descrição, unidade, quantidade, preço unitário base, janela início, janela fim, por pavimento)
ITEMS = {
    "OB-201": [
        ("1.1", "Serviços preliminares", "Instalação e manutenção do canteiro de obras", "vb", 1, 0, 0, 1, False),
        ("1.2", "Serviços preliminares", "Tapume em chapa compensada h=2,20 m, com pintura", "m", 186, 168.40, 0, 1, False),
        ("1.3", "Serviços preliminares", "Locação da obra com gabarito de madeira", "m²", 1840, 9.85, 0, 1, False),
        ("2.1", "Infraestrutura", "Escavação mecanizada dos subsolos, carga e bota-fora", "m³", 9800, 58.20, 0, 4, False),
        ("2.2", "Infraestrutura", "Estaca hélice contínua d=50 cm", "m", 3420, 162.00, 1, 4, False),
        ("2.3", "Infraestrutura", "Blocos de coroamento e vigas baldrame, concreto fck 30 MPa", "m³", 610, 1480.00, 2, 5, False),
        ("2.4", "Infraestrutura", "Cortina de contenção em concreto armado", "m²", 1150, 612.00, 2, 5, False),
        ("3.1", "Supraestrutura", "Concreto usinado bombeável fck 35 MPa (pilares, vigas e lajes)", "m³", 6480, 698.00, 4, 16, True),
        ("3.2", "Supraestrutura", "Armação em aço CA-50/CA-60, corte, dobra e montagem", "kg", 712000, 10.85, 4, 16, False),
        ("3.3", "Supraestrutura", "Fôrma em chapa compensada plastificada 18 mm, com escoramento", "m²", 38900, 96.50, 4, 16, False),
        ("4.1", "Alvenaria", "Alvenaria de vedação em bloco cerâmico 14x19x29 cm", "m²", 21600, 88.40, 8, 19, True),
        ("4.2", "Alvenaria", "Alvenaria de vedação em bloco cerâmico 9x19x29 cm", "m²", 6300, 74.10, 9, 20, False),
        ("4.3", "Alvenaria", "Vergas e contravergas pré-moldadas", "m", 4950, 38.60, 8, 19, False),
        ("5.1", "Instalações elétricas e telecom", "Infraestrutura elétrica: eletrodutos, caixas e quadros (por ponto)", "pto", 5120, 186.00, 9, 20, False),
        ("5.2", "Instalações elétricas e telecom", "Enfiação e cabeamento elétrico e lógico", "m", 96000, 7.95, 13, 22, False),
        ("5.3", "Instalações elétricas e telecom", "Quadros de distribuição dos apartamentos, montados", "un", 64, 2860.00, 18, 22, False),
        ("5.4", "Instalações elétricas e telecom", "Entrada de energia e subestação abrigada", "vb", 1, 412000.00, 19, 23, False),
        ("6.1", "Instalações hidrossanitárias", "Tubulação de água fria e quente em PPR, com conexões", "m", 14800, 64.30, 9, 21, False),
        ("6.2", "Instalações hidrossanitárias", "Esgoto e águas pluviais em PVC série reforçada", "m", 9600, 52.80, 9, 21, False),
        ("6.3", "Instalações hidrossanitárias", "Reservatórios, barrilete e recalque", "vb", 1, 286000.00, 17, 21, False),
        ("7.1", "Impermeabilização", "Manta asfáltica 4 mm em lajes, terraços e reservatórios", "m²", 3900, 118.00, 12, 22, False),
        ("7.2", "Impermeabilização", "Argamassa polimérica em áreas molhadas", "m²", 5200, 46.50, 12, 21, False),
        ("8.1", "Revestimentos", "Chapisco e reboco interno", "m²", 58400, 38.20, 11, 21, False),
        ("8.2", "Revestimentos", "Gesso liso em paredes e tetos", "m²", 41000, 29.70, 13, 22, False),
        ("8.3", "Revestimentos", "Revestimento cerâmico em paredes de áreas molhadas", "m²", 9700, 92.40, 14, 22, False),
        ("8.4", "Revestimentos", "Reboco e textura acrílica na fachada", "m²", 12300, 84.60, 15, 22, False),
        ("9.1", "Pisos", "Contrapiso em argamassa e=5 cm", "m²", 16900, 41.90, 11, 21, True),
        ("9.2", "Pisos", "Porcelanato 60x60 cm nos apartamentos, assentado e rejuntado", "m²", 8900, 132.00, 16, 23, False),
        ("9.3", "Pisos", "Porcelanato 60x60 cm nas áreas comuns, assentado e rejuntado", "m²", 1450, 138.00, 18, 23, False),
        ("10.1", "Esquadrias", "Esquadrias de alumínio com vidro, instaladas", "m²", 2260, 742.00, 16, 23, False),
        ("10.2", "Esquadrias", "Portas de madeira completas (batente, folha e ferragens)", "un", 452, 1185.00, 18, 23, False),
        ("10.3", "Esquadrias", "Guarda-corpo em vidro laminado com perfil de alumínio", "m", 680, 698.00, 18, 23, False),
        ("11.1", "Pintura", "Pintura látex acrílica em paredes e tetos, 2 demãos", "m²", 98000, 21.40, 17, 23, False),
        ("11.2", "Pintura", "Pintura epóxi no piso da garagem", "m²", 3600, 64.00, 20, 23, False),
        ("12.1", "Louças e metais", "Louças, metais e acessórios sanitários (conjunto por banheiro)", "cj", 192, 2340.00, 20, 23, False),
        ("13.1", "Lazer e cobertura", "Piscina adulto e infantil: estrutura, revestimento e equipamentos", "vb", 1, 368000.00, 17, 23, False),
        ("13.2", "Lazer e cobertura", "Churrasqueira e espaço gourmet da cobertura", "vb", 1, 156000.00, 20, 23, False),
        ("13.3", "Lazer e cobertura", "Paisagismo e urbanização do térreo", "m²", 1100, 148.00, 21, 23, False),
        ("14.1", "Administração e limpeza", "Administração local da obra", "mês", 24, 0, 0, 23, False),
        ("14.2", "Administração e limpeza", "Limpeza permanente e final da obra", "mês", 24, 18400.00, 0, 23, False),
    ],
    "OB-202": [
        ("1.1", "Serviços preliminares", "Mobilização, canteiro e ligações provisórias", "vb", 1, 0, 0, 1, False),
        ("1.2", "Serviços preliminares", "Andaimes fachadeiros, bandejas e telas de proteção", "mês", 18, 21800.00, 0, 17, False),
        ("2.1", "Estrutura", "Concreto usinado bombeável fck 40 MPa", "m³", 4920, 742.00, 1, 14, True),
        ("2.2", "Estrutura", "Armação em aço CA-50/CA-60", "kg", 568000, 11.10, 1, 14, False),
        ("2.3", "Estrutura", "Fôrmas metálicas e escoramento (locação e montagem)", "m²", 27400, 88.00, 1, 14, False),
        ("2.4", "Estrutura", "Lajes protendidas: cordoalhas, ancoragens e protensão", "m²", 15600, 62.50, 1, 14, False),
        ("3.1", "Vedações", "Alvenaria em bloco de concreto 14x19x39 cm", "m²", 9800, 92.80, 4, 14, True),
        ("3.2", "Vedações", "Shafts e fechamentos em drywall", "m²", 6200, 118.00, 7, 15, False),
        ("4.1", "Impermeabilização", "Impermeabilização cristalizante nos subsolos", "m²", 4300, 74.00, 1, 6, False),
        ("4.2", "Impermeabilização", "Manta asfáltica na cobertura e terraços", "m²", 1900, 126.00, 12, 16, False),
        ("5.1", "Revestimentos", "Chapisco, emboço e reboco interno", "m²", 22600, 41.20, 6, 15, False),
        ("5.2", "Revestimentos", "Contrapiso autonivelante", "m²", 14200, 52.40, 7, 15, True),
        ("5.3", "Revestimentos", "Forro em gesso acartonado", "m²", 11800, 78.00, 10, 16, False),
        ("6.1", "Fachada", "Fachada em porcelanato técnico e ACM", "m²", 6900, 486.00, 10, 17, False),
        ("6.2", "Fachada", "Pele de vidro (structural glazing)", "m²", 3400, 1240.00, 12, 17, False),
        ("7.1", "Pisos", "Piso elevado nas áreas técnicas", "m²", 2100, 312.00, 13, 17, False),
        ("7.2", "Pisos", "Porcelanato no hall e áreas comuns", "m²", 2650, 168.00, 12, 17, False),
        ("8.1", "Pintura", "Pintura interna látex acrílica", "m²", 36500, 22.80, 12, 17, False),
        ("8.2", "Pintura", "Pintura epóxi e demarcação da garagem", "m²", 5800, 58.00, 14, 17, False),
        ("9.1", "Esquadrias e acabamentos", "Portas corta-fogo com ferragens", "un", 68, 3420.00, 13, 17, False),
        ("9.2", "Esquadrias e acabamentos", "Louças e metais das áreas comuns (conjunto)", "cj", 54, 2980.00, 14, 17, False),
        ("10.1", "Administração", "Administração local da obra", "mês", 18, 0, 0, 17, False),
        ("10.2", "Administração", "Limpeza final e desmobilização", "vb", 1, 96000.00, 16, 17, False),
    ],
    "OB-203": [
        ("1.1", "Serviços preliminares", "Mobilização, proteções e isolamento das áreas em funcionamento", "vb", 1, 0, 0, 0, False),
        ("1.2", "Serviços preliminares", "Demolições e retiradas, com caçamba", "m²", 1380, 42.00, 0, 1, False),
        ("2.1", "Vedações e instalações", "Alvenaria e fechamentos em drywall", "m²", 1250, 136.00, 1, 3, False),
        ("2.2", "Vedações e instalações", "Instalações elétricas e de lógica (refeitas)", "pto", 640, 268.00, 1, 4, False),
        ("2.3", "Vedações e instalações", "Instalações hidrossanitárias e de gases medicinais", "vb", 1, 186000.00, 1, 4, False),
        ("2.4", "Vedações e instalações", "Infraestrutura de ar-condicionado (drenos e tubulação frigorígena)", "vb", 1, 94000.00, 2, 4, False),
        ("3.1", "Acabamentos", "Forro de gesso e sancas", "m²", 1620, 84.00, 2, 4, False),
        ("3.2", "Acabamentos", "Piso vinílico hospitalar em manta, soldado", "m²", 1480, 168.00, 3, 5, False),
        ("3.3", "Acabamentos", "Revestimento cerâmico em áreas molhadas", "m²", 520, 112.00, 2, 4, False),
        ("3.4", "Acabamentos", "Pintura epóxi e acrílica em paredes e tetos", "m²", 5900, 34.50, 3, 5, False),
        ("4.1", "Esquadrias e equipamentos", "Esquadrias e portas, incluindo portas de correr hospitalares", "un", 74, 3680.00, 3, 5, False),
        ("4.2", "Esquadrias e equipamentos", "Louças, metais e bancadas", "cj", 46, 2650.00, 4, 5, False),
        ("5.1", "Administração", "Administração local", "mês", 6, 0, 0, 5, False),
        ("5.2", "Administração", "Limpeza final e entrega", "vb", 1, 28000.00, 5, 5, False),
    ],
    "OB-198": [
        ("1.1", "Serviços preliminares", "Canteiro de obras e ligações provisórias", "vb", 1, 0, 0, 1, False),
        ("2.1", "Infraestrutura", "Fundações em estaca hélice e blocos", "vb", 1, 1240000.00, 0, 4, False),
        ("2.2", "Infraestrutura", "Contenções e subsolos", "m²", 980, 598.00, 1, 5, False),
        ("3.1", "Supraestrutura", "Estrutura de concreto armado (concreto, aço e fôrmas)", "m³", 3980, 1780.00, 4, 15, True),
        ("4.1", "Alvenaria", "Alvenaria de vedação em bloco cerâmico", "m²", 19400, 84.00, 8, 18, False),
        ("5.1", "Instalações", "Instalações elétricas, telecom e SPDA", "vb", 1, 1380000.00, 9, 23, False),
        ("5.2", "Instalações", "Instalações hidrossanitárias, gás e incêndio", "vb", 1, 1120000.00, 9, 23, False),
        ("6.1", "Impermeabilização", "Impermeabilização geral", "m²", 6100, 92.00, 12, 22, False),
        ("7.1", "Revestimentos", "Revestimentos internos (reboco, gesso e cerâmica)", "m²", 61000, 52.00, 11, 23, False),
        ("7.2", "Revestimentos", "Fachada: reboco, textura e pastilhas", "m²", 9800, 112.00, 15, 24, False),
        ("8.1", "Pisos", "Contrapiso e porcelanato", "m²", 11800, 168.00, 15, 25, False),
        ("9.1", "Esquadrias", "Esquadrias de alumínio, portas e guarda-corpos", "vb", 1, 1460000.00, 16, 25, False),
        ("10.1", "Pintura", "Pintura interna e externa", "m²", 78000, 19.80, 18, 26, False),
        ("11.1", "Louças e metais", "Louças, metais e bancadas", "cj", 144, 2280.00, 21, 26, False),
        ("12.1", "Lazer e urbanização", "Área de lazer, paisagismo e urbanização", "vb", 1, 620000.00, 22, 26, False),
        ("13.1", "Elevadores", "Elevadores: casa de máquinas, montagem e entrega", "vb", 1, 0, 20, 26, False),
        ("14.1", "Administração", "Administração local da obra", "mês", 27, 0, 0, 26, False),
        ("14.2", "Administração", "Limpeza final, ligações definitivas e entrega", "vb", 1, 210000.00, 25, 26, False),
    ],
}
ADMIN_SHARE = {"OB-201": Decimal("0.082"), "OB-202": Decimal("0.088"), "OB-203": Decimal("0.11"), "OB-198": Decimal("0.078")}
ELEV_BURITIS = Decimal("1180000.00")


def build_budget(oid):
    """Scale the base prices so the planilha adds up exactly to the contract value."""
    o = OB[oid]
    rows = ITEMS[oid]
    V = o["valor"]
    admin_code = [r[0] for r in rows if r[2].startswith("Administração local")][0]
    first_vb = rows[0][0]
    admin_qty = [r[4] for r in rows if r[0] == admin_code][0]
    admin_total_target = r2(V * ADMIN_SHARE[oid])
    admin_price = r2(admin_total_target / admin_qty)
    fixed = {}
    if oid == "OB-198":
        fixed["13.1"] = ELEV_BURITIS
    others = [r for r in rows if r[0] not in (admin_code, first_vb) and r[0] not in fixed]
    canteiro_target = r2(V * Decimal("0.012"))
    # Quantities in the item list are a first sketch: scale the measured quantities (areas, volumes, lengths, weights)
    # so that realistic unit prices add up to the contract value. Counts (flats, doors, kits) and 9.3 stay as they are.
    tgt = V - admin_price * admin_qty - canteiro_target - sum(fixed.values())
    elig = [r for r in others if r[3] in ("m²", "m³", "m", "kg", "pto") and not (oid == "OB-201" and r[0] == "9.3")]
    inel = sum(Decimal(str(r[4])) * Decimal(str(r[5])) for r in others if r not in elig)
    el = sum(Decimal(str(r[4])) * Decimal(str(r[5])) for r in elig)
    qs = (tgt - inel) / el
    if qs < Decimal("0.97"):
        step = {"kg": 100, "m³": 5, "m²": 10, "m": 10, "pto": 10}
        rows = [(it, et, de, un, (int((Decimal(str(q)) * qs / step[un]).quantize(Decimal("1"), ROUND_HALF_UP)) * step[un]
                                  if r in elig else q), pr, a, b, fl)
                for r in rows for (it, et, de, un, q, pr, a, b, fl) in [r]]
        others = [r for r in rows if r[0] not in (admin_code, first_vb) and r[0] not in fixed]
    base_sum = sum(Decimal(str(r[4])) * Decimal(str(r[5])) for r in others)
    k = (V - admin_price * admin_qty - canteiro_target - sum(fixed.values())) / base_sum
    out = []
    for (it, etapa, desc, un, qty, price, a, b, floor) in rows:
        q = Decimal(str(qty))
        if it == admin_code:
            p = admin_price
        elif it in fixed:
            p = fixed[it]
        elif it == first_vb:
            p = None
        else:
            p = r2(Decimal(str(price)) * k)
        out.append({"obra": oid, "item": it, "etapa": etapa, "descricao": desc, "unidade": un, "quantidade": q,
                    "preco_unitario": p, "janela_ini": a, "janela_fim": b, "por_pavimento": floor, "origem": o["contrato"]})
    rest = sum(r["quantidade"] * r["preco_unitario"] for r in out if r["preco_unitario"] is not None)
    for r in out:
        if r["preco_unitario"] is None:
            r["preco_unitario"] = V - rest
    for r in out:
        r["total"] = r2(r["quantidade"] * r["preco_unitario"])
    assert sum(r["total"] for r in out) == V, oid
    return out


BUDGET = {oid: build_budget(oid) for oid in OB}


def bitem(oid, it):
    return next(r for r in BUDGET[oid] if r["item"] == it)


# ---------------------------------------------------------------- change orders (alterações) and addenda
ADITIVOS = [
    {"id": "AD-198-01", "obra": "OB-198", "numero": 1, "data": D(2025, 11, 10), "valor": ZERO,
     "objeto": "Prorrogação do prazo de execução em 3 meses (término em 31/07/2026), sem alteração de valor",
     "itens": [], "alt": ""},
    {"id": "AD-201-01", "obra": "OB-201", "numero": 1, "data": D(2025, 9, 22), "valor": ZERO,
     "objeto": "Substituição da marca de referência das esquadrias de alumínio, sem alteração de valor", "itens": [], "alt": ""},
    {"id": "AD-201-02", "obra": "OB-201", "numero": 2, "data": D(2026, 3, 18), "valor": ZERO,
     "objeto": "Apostilamento do reajuste anual pelo INCC-DI a partir da medição de março de 2026", "itens": [], "alt": ""},
    {"id": "AD-201-03", "obra": "OB-201", "numero": 3, "data": D(2026, 8, 20), "valor": Decimal("46806.00"),
     "objeto": "Troca do porcelanato 60x60 cm por 80x80 cm retificado nas áreas comuns (diferença de material e mão de obra)",
     "itens": [("9.3A", "Pisos", "Acréscimo: diferença para porcelanato 80x80 cm retificado nas áreas comuns", "m²",
                Decimal("1450"), Decimal("32.28"), 18, 23, False)], "alt": "ALT-01"},
    {"id": "AD-202-01", "obra": "OB-202", "numero": 1, "data": D(2026, 10, 8), "valor": Decimal("187300.00"),
     "objeto": "Inclusão de brises em ACM na fachada norte (cor bronze), conforme projeto revisado R04",
     "itens": [("6.3", "Fachada", "Acréscimo: brises verticais em ACM na fachada norte", "m²", Decimal("400"),
                Decimal("468.25"), 14, 17, False)], "alt": "ALT-04"},
    {"id": "AD-203-01", "obra": "OB-203", "numero": 1, "data": D(2026, 8, 14), "valor": Decimal("58000.00"),
     "objeto": "Blindagem radiológica da nova sala de raio-X (argamassa baritada e porta plumbífera)",
     "itens": [("6.1", "Serviços adicionais", "Acréscimo: blindagem radiológica da sala de raio-X", "vb", Decimal("1"),
                Decimal("58000.00"), 3, 3, False)], "alt": "ALT-07"},
]
for ad in ADITIVOS:
    for (it, etapa, desc, un, q, p, a, b, fl) in ad["itens"]:
        BUDGET[ad["obra"]].append({"obra": ad["obra"], "item": it, "etapa": etapa, "descricao": desc, "unidade": un,
                                   "quantidade": q, "preco_unitario": p, "janela_ini": a, "janela_fim": b,
                                   "por_pavimento": fl, "origem": ad["id"], "total": r2(q * p)})
    assert sum(r2(q * p) for (_, _, _, _, q, p, *_) in ad["itens"]) == ad["valor"], ad["id"]
# Extra item measured without an addendum (ALT-03)
BUDGET["OB-201"].append({"obra": "OB-201", "item": "EX-01", "etapa": "Serviços extras",
                         "descricao": "Serviço extra: impermeabilização adicional da laje do térreo com manta asfáltica",
                         "unidade": "m²", "quantidade": Decimal("310"), "preco_unitario": Decimal("125.48"),
                         "janela_ini": 19, "janela_fim": 19, "por_pavimento": False, "origem": "sem aditivo (ALT-03)",
                         "total": r2(Decimal("310") * Decimal("125.48"))})

# Every change discussed on site. 'canal' is where the client approved it.
ALTERACOES = [
    {"id": "ALT-01", "obra": "OB-201", "data_pedido": D(2026, 6, 12), "data_aprovacao": D(2026, 6, 18),
     "solicitante": "Mônica Andrade (fiscal Lagoa Serena)", "aprovador_cliente": "Mônica Andrade", "canal": "WhatsApp + e-mail",
     "grupo": "Pampulha | Lagoa Serena x Serra do Ipê", "descricao": "Trocar o porcelanato 60x60 das áreas comuns por 80x80 retificado",
     "valor": Decimal("46806.00"), "aprovada": True, "executada": "set–nov 2026", "aditivo": "AD-201-03",
     "medida_em": "BM-201-19|BM-201-20|BM-201-21", "faturada": True, "situacao": "formalizada"},
    {"id": "ALT-02", "obra": "OB-201", "data_pedido": D(2026, 7, 6), "data_aprovacao": D(2026, 7, 9),
     "solicitante": "Heitor Campos (Grupo Orvalho)", "aprovador_cliente": "Mônica Andrade", "canal": "WhatsApp",
     "grupo": "Pampulha | Lagoa Serena x Serra do Ipê",
     "descricao": "Acrescentar ponto de ar-condicionado (dreno, tubulação e tomada) no segundo quarto e 2 tomadas USB por apartamento, nos 64 apartamentos",
     "valor": Decimal("112640.00"), "aprovada": True, "executada": "ago–out 2026", "aditivo": "",
     "medida_em": "", "faturada": False, "situacao": "aprovada no WhatsApp, executada, nunca medida nem faturada"},
    {"id": "ALT-03", "obra": "OB-201", "data_pedido": D(2026, 8, 24), "data_aprovacao": D(2026, 8, 27),
     "solicitante": "Carlos Pereira (Serra do Ipê)", "aprovador_cliente": "Mônica Andrade", "canal": "WhatsApp",
     "grupo": "Pampulha | Lagoa Serena x Serra do Ipê",
     "descricao": "Impermeabilização adicional da laje do térreo (sobre o subsolo) com manta asfáltica, 310 m²",
     "valor": Decimal("38898.80"), "aprovada": True, "executada": "set–out 2026", "aditivo": "",
     "medida_em": "BM-201-20", "faturada": True, "situacao": "medida como serviço extra sem aditivo"},
    {"id": "ALT-04", "obra": "OB-202", "data_pedido": D(2026, 8, 3), "data_aprovacao": D(2026, 9, 2),
     "solicitante": "Laura Vasconcelos (Mantiqueira Office)", "aprovador_cliente": "Thiago Rezende", "canal": "e-mail + aditivo",
     "grupo": "Savassi | Mantiqueira x Serra do Ipê", "descricao": "Brises verticais em ACM na fachada norte",
     "valor": Decimal("187300.00"), "aprovada": True, "executada": "nov 2026 (em andamento)", "aditivo": "AD-202-01",
     "medida_em": "BM-202-15", "faturada": False, "situacao": "formalizada; medida em novembro, NFS-e ainda não emitida"},
    {"id": "ALT-05", "obra": "OB-202", "data_pedido": D(2026, 7, 10), "data_aprovacao": D(2026, 7, 14),
     "solicitante": "Thiago Rezende (Mantiqueira Office)", "aprovador_cliente": "Thiago Rezende", "canal": "WhatsApp",
     "grupo": "Savassi | Mantiqueira x Serra do Ipê",
     "descricao": "Shaft adicional em drywall para dutos de exaustão do restaurante, do 1º ao 8º pavimento",
     "valor": Decimal("64200.00"), "aprovada": True, "executada": "ago–set 2026", "aditivo": "",
     "medida_em": "", "faturada": False, "situacao": "aprovada no WhatsApp, executada, nunca medida nem faturada"},
    {"id": "ALT-06", "obra": "OB-202", "data_pedido": D(2026, 9, 21), "data_aprovacao": D(2026, 9, 23),
     "solicitante": "Laura Vasconcelos (Mantiqueira Office)", "aprovador_cliente": "Thiago Rezende", "canal": "WhatsApp (áudio)",
     "grupo": "Savassi | Mantiqueira x Serra do Ipê",
     "descricao": "Reforço da laje do 7º pavimento para a academia (sobrecarga de 500 kgf/m²): fibra de carbono e chumbadores",
     "valor": Decimal("91500.00"), "aprovada": True, "executada": "out 2026", "aditivo": "",
     "medida_em": "", "faturada": False, "situacao": "aprovada por áudio no WhatsApp, executada, nunca medida nem faturada"},
    {"id": "ALT-07", "obra": "OB-203", "data_pedido": D(2026, 7, 28), "data_aprovacao": D(2026, 8, 3),
     "solicitante": "Dra. Cecília Prado (Vita Mater)", "aprovador_cliente": "Dra. Cecília Prado", "canal": "WhatsApp + aditivo",
     "grupo": "Reforma Vita Mater", "descricao": "Blindagem radiológica da nova sala de raio-X",
     "valor": Decimal("58000.00"), "aprovada": True, "executada": "set 2026", "aditivo": "AD-203-01",
     "medida_em": "BM-203-04", "faturada": True, "situacao": "formalizada"},
    {"id": "ALT-08", "obra": "OB-203", "data_pedido": D(2026, 8, 31), "data_aprovacao": D(2026, 9, 2),
     "solicitante": "Rogério Paiva (Vita Mater)", "aprovador_cliente": "Dra. Cecília Prado", "canal": "WhatsApp",
     "grupo": "Reforma Vita Mater",
     "descricao": "Trocar o piso vinílico do 1º e 2º pavimentos por manta vinílica condutiva (centro cirúrgico e hemodinâmica)",
     "valor": Decimal("27400.00"), "aprovada": True, "executada": "out–nov 2026", "aditivo": "",
     "medida_em": "", "faturada": False, "situacao": "aprovada no WhatsApp, executada, nunca medida nem faturada"},
    {"id": "ALT-09", "obra": "OB-201", "data_pedido": D(2026, 9, 18), "data_aprovacao": D(2026, 9, 22),
     "solicitante": "Heitor Campos (Grupo Orvalho)", "aprovador_cliente": "Mônica Andrade", "canal": "WhatsApp",
     "grupo": "Pampulha | Lagoa Serena x Serra do Ipê",
     "descricao": "Supressão: eliminar a churrasqueira e o espaço gourmet da cobertura (item 13.2); o cliente vai entregar o espaço livre",
     "valor": Decimal("-156000.00"), "aprovada": True, "executada": "não executado (suprimido)", "aditivo": "",
     "medida_em": "BM-201-21", "faturada": False,
     "situacao": "supressão acordada no WhatsApp; o item suprimido foi medido em novembro mesmo assim (40%)"},
    {"id": "ALT-10", "obra": "OB-202", "data_pedido": D(2026, 8, 11), "data_aprovacao": None,
     "solicitante": "André Souza (Serra do Ipê)", "aprovador_cliente": "", "canal": "WhatsApp",
     "grupo": "Savassi | Mantiqueira x Serra do Ipê",
     "descricao": "Trocar as esquadrias da linha 25 pela linha 30 nos pavimentos altos (proposta da construtora)",
     "valor": Decimal("73900.00"), "aprovada": False, "executada": "não", "aditivo": "", "medida_em": "", "faturada": False,
     "situacao": "recusada pelo cliente no WhatsApp"},
    {"id": "ALT-11", "obra": "OB-201", "data_pedido": D(2026, 10, 14), "data_aprovacao": None,
     "solicitante": "Carlos Pereira (Serra do Ipê)", "aprovador_cliente": "", "canal": "WhatsApp",
     "grupo": "Pampulha | Lagoa Serena x Serra do Ipê",
     "descricao": "Cobertura em policarbonato sobre a rampa da garagem",
     "valor": Decimal("41300.00"), "aprovada": False, "executada": "não", "aditivo": "", "medida_em": "", "faturada": False,
     "situacao": "proposta sem resposta (o cliente disse que ia avaliar)"},
]
ALT = {a["id"]: a for a in ALTERACOES}

# ---------------------------------------------------------------- physical progress and measurements
def month_list(o):
    return months(*o["inicio"], *add_months(*o["inicio"], o["meses"] - 1))


def plan_shares(a, b, n):
    """Planned share of an item per month index in window [a, b] (bell-shaped)."""
    w = list(range(a, b + 1))
    if len(w) == 1:
        return {a: Decimal("1")}
    k = len(w)
    raw = [1 + 1.6 * (1 - abs((i - (k - 1) / 2) / ((k - 1) / 2 or 1))) for i in range(k)]
    s = sum(raw)
    return {w[i]: Decimal(str(raw[i] / s)) for i in range(k)}


def floor_names(oid):
    o = OB[oid]
    if oid == "OB-201":
        return ["2º subsolo", "1º subsolo", "Térreo"] + [f"{i}º pavimento" for i in range(1, 17)] + ["Cobertura"]
    if oid == "OB-202":
        return ["2º subsolo", "1º subsolo", "Térreo"] + [f"{i}º pavimento" for i in range(1, 14)] + ["Cobertura"]
    if oid == "OB-198":
        return ["2º subsolo", "1º subsolo", "Térreo"] + [f"{i}º pavimento" for i in range(1, 13)]
    return [f"{i}º pavimento" for i in range(1, o["niveis"] + 1)]


def simulate(oid):
    """Executed quantity per item per month index (the truth on site). Returns {item: {t: qty}} and floor logs."""
    o = OB[oid]
    T = o["meses"]
    ex, floors_by = {}, {}
    fl_names = floor_names(oid)
    for b in BUDGET[oid]:
        it, q, un = b["item"], b["quantidade"], b["unidade"]
        a_, b_ = b["janela_ini"], min(b["janela_fim"], T - 1)
        shares = plan_shares(a_, b_, T)
        r = R("exec", oid, it)
        if un == "mês":
            ex[it] = {t: Decimal("1") for t in range(T)}
            continue
        if b["por_pavimento"]:
            nf = len(fl_names)
            per = q / nf
            done = 0
            ex[it], floors_by[it] = {}, {}
            cum_plan = Decimal("0")
            for t in range(a_, b_ + 1):
                cum_plan += shares[t]
                target = int((cum_plan * nf).quantize(Decimal("1"), ROUND_HALF_UP)) if t < b_ else nf
                jitter = r.choice([-1, 0, 0, 0, 1]) if t < b_ else 0
                target = max(done, min(nf, target + jitter))
                n = target - done
                ex[it][t] = rq(per * n, un) if n else ZERO
                floors_by[it][t] = fl_names[done:target]
                done = target
            # rounding: last floor absorbs the remainder
            tot = sum(ex[it].values())
            last_t = max(t for t in ex[it] if ex[it][t] > 0)
            ex[it][last_t] += q - tot
            continue
        ex[it] = {}
        acc = ZERO
        for t in range(a_, b_ + 1):
            if t == b_:
                qty = q - acc
            else:
                f = Decimal(str(r.uniform(0.82, 1.14)))
                qty = rq(q * shares[t] * f, un)
                if un == "vb":
                    qty = (shares[t] * f).quantize(Decimal("0.01"), ROUND_HALF_UP)
                qty = min(qty, q - acc)
            ex[it][t] = qty
            acc += qty
    return ex, floors_by


EXEC, FLOORS = {}, {}
for oid in OB:
    EXEC[oid], FLOORS[oid] = simulate(oid)

# Known deviations between what was executed and what was measured (traps), applied below.
# OB-201 item 4.1: masonry really exceeded the contracted area (project change, no addendum) - measured as executed.
EXCESS_41 = Decimal("994.00")
_t = 19  # Oct 2026 for OB-201 (Mar 2025 = 0)
EXEC["OB-201"]["4.1"][_t] = EXEC["OB-201"]["4.1"].get(_t, ZERO) + EXCESS_41
FLOORS["OB-201"]["4.1"].setdefault(_t, [])
# ALT-09: the barbecue area (13.2) was suppressed on 22/09/2026 - nothing is executed.
EXEC["OB-201"]["13.2"] = {t: ZERO for t in EXEC["OB-201"]["13.2"]}
# OB-202 contrapiso floors: the 5th floor appears in both Aug (t=11) and Sep (t=12) memória.
# OB-203 painting: 1,450 m² of the 2nd floor measured in Sep (t=3) but executed in Oct (t=4).
VM_PAINT = Decimal("1450.00")


def measured(oid, t, it):
    """What the boletim measures for item it at month index t (before traps on value)."""
    e = EXEC[oid].get(it, {}).get(t, ZERO)
    if oid == "OB-201" and it == "13.2" and t == 20:
        return Decimal("0.40")
    if oid == "OB-203" and it == "3.4":
        if t == 3:
            return e + VM_PAINT
        if t == 4:
            return e - VM_PAINT
    if oid == "OB-202" and it == "5.2" and t == 12:
        return e + FLOOR_AREA_202
    return e


fl202 = floor_names("OB-202")
FLOOR_AREA_202 = rq(bitem("OB-202", "5.2")["quantidade"] / len(fl202), "m²")
# make sure the 5th floor is measured in Aug (t=11) so the Sep duplicate is real
_f = FLOORS["OB-202"]["5.2"]
assert "5º pavimento" in sum((_f.get(t, []) for t in range(0, 12)), []), _f
_t5 = [t for t in _f if "5º pavimento" in _f[t]][0]
if _t5 != 11:
    # move the 5th floor to August: swap in the schedule
    _f[_t5].remove("5º pavimento")
    EXEC["OB-202"]["5.2"][_t5] -= FLOOR_AREA_202
    _f.setdefault(11, []).append("5º pavimento")
    EXEC["OB-202"]["5.2"][11] = EXEC["OB-202"]["5.2"].get(11, ZERO) + FLOOR_AREA_202

MEDICOES, MED_ITENS = [], []
for oid, o in OB.items():
    ml = month_list(o)
    acc_q = defaultdict(lambda: ZERO)
    acc_v = ZERO
    for t, (y, m) in enumerate(ml):
        if (y, m) > PERIOD_END:
            break
        n = t + 1
        bm = f"BM-{oid[3:]}-{n:02d}"
        fac = reajuste_factor(o, y, m)
        fac_applied = fac
        erro = ""
        if oid == "OB-202" and (y, m) == (2026, 11):
            fac_applied = Decimal("1")
            erro = "reajuste INCC não aplicado (planilha de novembro copiada de uma versão antiga)"
        vpi = ZERO
        lines = []
        for b in BUDGET[oid]:
            it = b["item"]
            if b["origem"].startswith("AD-"):
                ad = next(a for a in ADITIVOS if a["id"] == b["origem"])
                if D(y, m, 25) < ad["data"]:
                    continue
            qm = measured(oid, t, it)
            qe = EXEC[oid].get(it, {}).get(t, ZERO)
            if b["unidade"] == "mês":
                qm = qe = Decimal("1")
            vline = r2(qm * b["preco_unitario"])
            prev = acc_q[it]
            acc_q[it] += qm
            vpi += vline
            nota = ""
            if oid == "OB-201" and it == "4.1" and acc_q[it] > b["quantidade"] and prev <= b["quantidade"]:
                nota = "acumulado acima da quantidade contratada, sem aditivo"
            if oid == "OB-201" and it == "13.2" and qm:
                nota = "item suprimido no WhatsApp em 22/09/2026 (ALT-09), medido mesmo assim"
            if oid == "OB-202" and it == "5.2" and t == 12:
                nota = "5º pavimento medido de novo (já medido no BM-202-12)"
            if oid == "OB-203" and it == "3.4" and t == 3:
                nota = "inclui 1.450 m² do 2º pavimento ainda não executados (obra suspensa 08–17/09)"
            if it == "EX-01" and qm:
                nota = "serviço extra sem aditivo (ALT-03)"
            locais = FLOORS[oid].get(it, {}).get(t, [])
            if oid == "OB-202" and it == "5.2" and t == 12:
                locais = locais + ["5º pavimento"]
            lines.append({"bm": bm, "obra": oid, "item": it, "qtd_contratada": b["quantidade"], "preco_unitario": b["preco_unitario"],
                          "qtd_anterior": prev, "qtd_periodo": qm, "qtd_acumulada": acc_q[it],
                          "pct_acumulado": (acc_q[it] / b["quantidade"] * 100).quantize(Decimal("0.01"), ROUND_HALF_UP),
                          "valor_periodo_pi": vline, "qtd_executada_periodo": qe, "locais": locais, "nota": nota})
        reaj = r2(vpi * (fac_applied - 1))
        bruto = vpi + reaj
        devido = vpi + r2(vpi * (fac - 1))
        acc_prev = acc_v
        acc_v += bruto
        contrato_atual = o["valor"] + sum(a["valor"] for a in ADITIVOS if a["obra"] == oid and a["data"] <= D(y, m, 25))
        pct = (sum(min(acc_q[b["item"]], b["quantidade"]) * b["preco_unitario"] for b in BUDGET[oid]
                   if b["item"] in acc_q) / contrato_atual * 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
        p_ini = D(y, m, 26) - TD(days=31)
        p_ini = D(*add_months(y, m, -1), 26)
        p_fim = D(y, m, 25)
        emis = nbd(D(y, m, 26))
        MEDICOES.append({"bm": bm, "obra": oid, "numero": n, "mes": f"{y}-{m:02d}", "periodo_ini": p_ini, "periodo_fim": p_fim,
                         "data_emissao": emis, "data_aprovacao": None, "valor_pi": vpi, "fator_reajuste": fac,
                         "fator_aplicado": fac_applied, "reajuste": reaj, "valor_bruto": bruto, "valor_devido": devido,
                         "acumulado_anterior": acc_prev, "acumulado": acc_v, "contrato_atual": contrato_atual,
                         "pct_fisico": pct, "no_periodo": (y, m) >= PERIOD_START, "nfse": "", "status": "", "erro": erro})
        MED_ITENS.extend(lines)
MED = {m["bm"]: m for m in MEDICOES}

# Approval of each boletim by the client's inspector (fiscal) and the NFS-e that follows.
APPROVAL_LAG = {"C1": (2, 4), "C2": (3, 5), "C3": (1, 3), "C4": (2, 3)}
for m in MEDICOES:
    o = OB[m["obra"]]
    r = R("aprov", m["bm"])
    m["data_aprovacao"] = add_bd(m["data_emissao"], r.randint(*APPROVAL_LAG[o["cliente"]]))
    m["status"] = "aprovado"
# Vita Mater final boletim (Nov 2026): client has not approved it (punch list) at the end of the data.
MED["BM-203-06"]["data_aprovacao"] = None
MED["BM-203-06"]["status"] = "aguardando aprovação do cliente (lista de pendências)"
# Savassi November boletim (with the ACM brises) approved only on 03/12 (after the data period)
MED["BM-202-15"]["data_aprovacao"] = D(2026, 12, 3)
MED["BM-202-15"]["status"] = "aprovado em 03/12/2026 (fora do período); NFS-e não emitida até 30/11"
# Glosa on Pampulha September: inspector cuts R$ 23.450,00 of painting after the NFS-e was issued.
GLOSA_201_19 = Decimal("23450.00")

# ---------------------------------------------------------------- NFS-e issued (one per approved boletim)
NFSE = []
DUE_DAYS = {"C1": 25, "C2": 30, "C3": 15, "C4": 20}  # payment term in each contract, days after the NFS-e
nfse_no = 1180  # running number of Serra do Ipê's NFS-e (history before the period)
first_hist = sorted(MEDICOES, key=lambda m: (m["data_aprovacao"] or D(2099, 1, 1), m["obra"]))
for m in first_hist:
    if not m["data_aprovacao"] or m["data_aprovacao"] > P1:
        continue
    o = OB[m["obra"]]
    c = CLI[o["cliente"]]
    nfse_no += 1
    r = R("nfse", m["bm"])
    emis = m["data_aprovacao"] if r.random() < 0.6 else add_bd(m["data_aprovacao"], 1)
    G = m["valor_bruto"]
    mat = r2(G * o["materiais_pct"])
    base_iss = G - mat
    iss = r2(base_iss * ISS_RATE)
    iss_ret = True
    erro = ""
    base_inss = r2(G * INSS_MO_PCT) if o["inss"] else ZERO
    inss = r2(base_inss * INSS_RATE) if o["inss"] else ZERO
    if m["bm"] == "BM-202-11":  # Jul 2026 Savassi: INSS withheld on the gross value
        base_inss = G
        inss = r2(G * INSS_RATE)
        erro = "INSS retido calculado sobre o valor bruto, sem a dedução de materiais prevista no contrato"
    if m["bm"] == "BM-203-03":  # Aug 2026 Vita Mater: ISS not marked as withheld
        iss_ret = False
        erro = "NFS-e emitida sem a retenção do ISS pelo tomador; a clínica pagou o bruto e o ISS ficou para a construtora recolher"
    cauc = r2(G * CAUCAO) if o["caucao"] else ZERO
    liquido = G - (iss if iss_ret else ZERO) - inss - cauc
    venc = nbd(emis + TD(days=DUE_DAYS[o["cliente"]]))
    NFSE.append({"numero": nfse_no, "chave": chave_nfse(emis, CO_CNPJ, nfse_no, r), "data_emissao": emis,
                 "competencia": m["mes"], "obra": m["obra"], "cliente": o["cliente"], "bm": m["bm"],
                 "valor_servicos": G, "deducao_materiais": mat, "base_iss": base_iss, "aliquota_iss": ISS_RATE,
                 "iss": iss, "iss_retido": iss_ret, "base_inss": base_inss, "inss_retido": inss, "caucao": cauc,
                 "valor_liquido": liquido, "vencimento": venc, "cbs_info": r2(G * Decimal("0.009")),
                 "ibs_info": r2(G * Decimal("0.001")), "no_periodo": emis >= P0, "recebido": ZERO,
                 "data_recebimento": None, "saldo": ZERO, "status": "", "erro": erro})
    m["nfse"] = nfse_no
NF_BY_BM = {n["bm"]: n for n in NFSE}

# ---------------------------------------------------------------- receipts from clients
RECEB = []


def receive(n, d, valor, nota="", tipo="medição"):
    c = CLI[n["cliente"]]
    RECEB.append({"id": f"RC-{len(RECEB) + 1:03d}", "data": d, "obra": n["obra"], "cliente": n["cliente"],
                  "pagador_extrato": c["pagador_extrato"], "pagador_cnpj": c["pagador_cnpj"], "valor": valor,
                  "nfse": n["numero"] if n else "", "tipo": tipo, "nota": nota})


PAY_DELAY = {"C1": (0, 3), "C2": (-2, 1), "C3": (0, 2), "C4": (0, 2)}
for n in NFSE:
    if n["vencimento"] < P0 - TD(days=5):
        n["recebido"], n["data_recebimento"], n["status"] = n["valor_liquido"], n["vencimento"], "recebida (antes do período)"
        continue
    r = R("rec", n["numero"])
    d = n["vencimento"] + TD(days=r.randint(*PAY_DELAY[n["cliente"]]))
    d = nbd(d)
    valor = n["valor_liquido"]
    nota = ""
    if n["bm"] == "BM-201-19":
        valor = n["valor_liquido"] - GLOSA_201_19
        nota = f"glosa de R$ 23.450,00 (pintura do 9º ao 12º pavimento) informada por e-mail depois da NFS-e"
    if n["bm"] == "BM-203-03":
        valor = n["valor_servicos"]
        nota = "a clínica pagou o valor bruto: a NFS-e não destacou o ISS retido"
    if n["cliente"] == "C1" and n["competencia"] in ("2026-10",):
        continue  # Lagoa Serena October not paid by 30/11 (cash squeeze at the group, see emails)
    if d > P1:
        continue
    receive(n, d, valor, nota)
    n["recebido"], n["data_recebimento"] = valor, d
for n in NFSE:
    n["saldo"] = n["valor_liquido"] - n["recebido"] if n["recebido"] < n["valor_liquido"] else ZERO
    if not n["status"]:
        if n["recebido"] >= n["valor_liquido"]:
            n["status"] = "recebida"
        elif n["recebido"]:
            n["status"] = "recebida com glosa (saldo em aberto)"
        else:
            n["status"] = "em aberto (vencida)" if n["vencimento"] < P1 else "em aberto (a vencer)"

# Caução of Buritis: released after the final acceptance, minus R$ 85.000 kept for snag-list items (email only)
CAUC_198 = sum(n["caucao"] for n in NFSE if n["obra"] == "OB-198")
CAUC_198_HIST = sum(r2(m["valor_bruto"] * CAUCAO) for m in MEDICOES if m["obra"] == "OB-198" and not m["nfse"])
CAUC_198_TOTAL = sum(r2(m["valor_bruto"] * CAUCAO) for m in MEDICOES if m["obra"] == "OB-198")
CAUC_198_RETIDA = Decimal("85000.00")
RECEB.append({"id": f"RC-{len(RECEB) + 1:03d}", "data": D(2026, 10, 20), "obra": "OB-198", "cliente": "C4",
              "pagador_extrato": CLI["C4"]["pagador_extrato"], "pagador_cnpj": CLI["C4"]["cnpj"],
              "valor": CAUC_198_TOTAL - CAUC_198_RETIDA, "nfse": "", "tipo": "devolução de caução",
              "nota": "devolução da caução contratual após o termo de recebimento definitivo (30/09/2026), "
                      "com R$ 85.000,00 retidos pela Ventura até a conclusão das pendências de pós-obra"})

# ---------------------------------------------------------------- suppliers
FORN = []


def add_forn(code, razao, fantasia, tipo, cidade, cep, ender, crt, prazo, sienge, email, contato, simples=False):
    r = R("forn", code)
    FORN.append({"code": code, "razao_social": razao, "nome_fantasia": fantasia, "tipo": tipo, "cnpj": cnpj(r),
                 "ie": ie_mg(r) if tipo in ("material",) else "", "im": im_bh(r) if tipo in ("subempreiteiro", "serviço", "locação") else "",
                 "crt": crt, "endereco": ender, "cidade": cidade, "uf": "MG", "cep": cep, "condicao_pagamento": prazo,
                 "sienge_credor": sienge, "email": email, "contato": contato})


for args in [
    ("F01", "Concreto Itatiaia Ltda.", "Concreto Itatiaia", "material", "Contagem", "32210-130", "Rodovia Fernão Dias, km 494, Jardim Riacho", 3, "28 ddl", 312, "faturamento@concretoitatiaia.com.br", "Wesley Prates"),
    ("F02", "Ferro e Aço Barreiro Distribuidora Ltda.", "Aço Barreiro", "material", "Belo Horizonte", "30640-010", "Avenida Afonso Vaz de Melo, 1850, Barreiro", 3, "28/56 ddl", 318, "vendas@acobarreiro.com.br", "Gilmar Couto"),
    ("F03", "Depósito Cabana Materiais de Construção Ltda.", "Depósito Cabana", "material", "Belo Horizonte", "30575-390", "Avenida Barão Homem de Melo, 3920, Estoril", 1, "28 ddl", 325, "nfe@depositocabana.com.br", "Rosângela Dias"),
    ("F04", "Cerâmica Vale do Paraopeba Ltda.", "Cerâmica Paraopeba", "material", "Igarapé", "32900-000", "Estrada Municipal IGP-040, s/n, Zona Rural", 3, "30/60 ddl", 331, "comercial@ceramicaparaopeba.com.br", "Edson Lacerda"),
    ("F05", "Eletro Fios Contorno Comércio Ltda.", "Eletro Fios", "material", "Belo Horizonte", "30110-917", "Avenida do Contorno, 3210, Santa Efigênia", 3, "28 ddl", 336, "nfe@eletrofioscontorno.com.br", "Marcelo Quintão"),
    ("F06", "Hidro Minas Tubos e Conexões Ltda.", "Hidro Minas", "material", "Betim", "32604-115", "Avenida Juiz Marco Túlio Isaac, 2215, Jardim Teresópolis", 3, "28 ddl", 341, "vendas@hidrominas.com.br", "Fabiana Torres"),
    ("F07", "Porcelanatos Serra Azul Comércio Ltda.", "Serra Azul Revestimentos", "material", "Belo Horizonte", "31270-705", "Avenida Antônio Carlos, 6900, Pampulha", 3, "30/60/90 ddl", 344, "pedidos@serraazulrevestimentos.com.br", "Bruno Melgaço"),
    ("F08", "Alumínio Horizonte Esquadrias Ltda.", "Alumínio Horizonte", "material", "Sabará", "34505-480", "Rua dos Metalúrgicos, 120, Distrito Industrial", 3, "30% pedido / 70% 30 ddl", 349, "financeiro@aluminiohorizonte.com.br", "Renato Gouveia"),
    ("F09", "Tintas Gameleira Distribuidora Ltda.", "Tintas Gameleira", "material", "Belo Horizonte", "30510-000", "Avenida Amazonas, 7120, Gameleira", 1, "28 ddl", 352, "nfe@tintasgameleira.com.br", "Cristiane Lobo"),
    ("F10", "Impermax Minas Comércio de Impermeabilizantes Ltda.", "Impermax Minas", "material", "Belo Horizonte", "31150-000", "Avenida Cristiano Machado, 2480, Cidade Nova", 3, "28 ddl", 358, "vendas@impermaxminas.com.br", "Leandro Bicalho"),
    ("F11", "Madeireira Rio das Velhas Ltda.", "Madeireira Rio das Velhas", "material", "Santa Luzia", "33040-260", "Avenida Brasília, 1460, São Benedito", 1, "28 ddl", 361, "madeireirariodasvelhas@gmail.com", "Josias Prado"),
    ("F12", "Gesso e Drywall Belo Vale Ltda.", "Belo Vale Drywall", "subempreiteiro", "Belo Horizonte", "31035-560", "Rua Itajubá, 1090, Floresta", 1, "10 dias após medição", 402, "financeiro@belovaledrywall.com.br", "Alexandre Peixoto"),
    ("F13", "JR Instalações Elétricas Ltda.", "JR Instalações", "subempreiteiro", "Belo Horizonte", "31110-050", "Rua Jacuí, 2240, Concórdia", 1, "10 dias após medição", 405, "jrinstalacoes.adm@gmail.com", "José Ronaldo Matias"),
    ("F14", "Hidrotec Instalações Hidráulicas Ltda.", "Hidrotec", "subempreiteiro", "Contagem", "32041-380", "Rua Tenente Jair, 77, Eldorado", 3, "10 dias após medição", 409, "medicoes@hidrotecinstalacoes.com.br", "Caio Brant"),
    ("F15", "Pinturas Ouro Preto Serviços Ltda.", "Pinturas Ouro Preto", "subempreiteiro", "Belo Horizonte", "30421-118", "Rua Platina, 1525, Prado", 1, "10 dias após medição", 413, "pinturasouropreto@yahoo.com.br", "Geraldo Ventura"),
    ("F16", "Impermeabilizadora Sol Nascente Ltda.", "Sol Nascente Impermeabilização", "subempreiteiro", "Belo Horizonte", "30880-460", "Rua Jaguari, 350, Califórnia", 1, "10 dias após medição", 416, "solnascente.imper@gmail.com", "Wanderley Faria"),
    ("F17", "Locaminas Andaimes e Equipamentos Ltda.", "Locaminas", "locação", "Contagem", "32315-040", "Avenida General David Sarnoff, 4300, Cidade Industrial", 3, "mensal, vencimento dia 15", 420, "cobranca@locaminas.com.br", "Sílvia Amaral"),
    ("F19", "Construmão Empreiteira de Mão de Obra Ltda.", "Construmão", "subempreiteiro", "Ribeirão das Neves", "33805-300", "Rua Itaúna, 412, Justinópolis", 1, "10 dias após medição", 421, "construmao.empreiteira@gmail.com", "Adilson Pires"),
    ("F20", "Bom Sabor Refeições Coletivas Ltda.", "Bom Sabor Refeições", "serviço", "Belo Horizonte", "31270-010", "Rua Gurupi, 188, São Luiz", 1, "mensal, vencimento dia 10", 425, "bomsabor.refeicoes@gmail.com", "Marlene Reis"),
    ("F21", "Entulho Certo Caçambas Ltda.", "Entulho Certo", "serviço", "Belo Horizonte", "31710-000", "Rua Padre Pedro Pinto, 3300, Venda Nova", 1, "mensal, vencimento dia 10", 427, "financeiro@entulhocerto.com.br", "Josiane Lemos"),
    ("F18", "Imobiliária Lourdes Patrimonial Ltda.", "Lourdes Patrimonial", "serviço", "Belo Horizonte", "30170-010", "Rua Rio de Janeiro, 2201, Lourdes", 3, "mensal, vencimento dia 5", 430, "adm@lourdespatrimonial.com.br", "Neide Salgado"),
]:
    add_forn(*args)
FO = {f["code"]: f for f in FORN}
SUBS = [f["code"] for f in FORN if f["tipo"] == "subempreiteiro"]

# ---------------------------------------------------------------- materials catalog (Sienge insumos) and consumption
# insumo: (código Sienge, descrição, unidade, fornecedor, preço, consumo por unidade do item, itens que consomem)
INSUMOS = [
    ("1001", "CONCRETO USINADO BOMBEAVEL FCK 35 MPA BRITA 1 SLUMP 12", "m³", "F01", "512.00", 1.02, {"OB-201": ["3.1"], "OB-198": []}),
    ("1002", "CONCRETO USINADO BOMBEAVEL FCK 40 MPA BRITA 1 SLUMP 14", "m³", "F01", "548.00", 1.02, {"OB-202": ["2.1"]}),
    ("1003", "CONCRETO USINADO FCK 30 MPA BRITA 1", "m³", "F01", "486.00", 1.03, {"OB-201": ["2.3"]}),
    ("1101", "ACO CA-50 10,0 MM BARRA 12 M", "kg", "F02", "6.42", 0.62, {"OB-201": ["3.2"], "OB-202": ["2.2"]}),
    ("1102", "ACO CA-50 12,5 MM BARRA 12 M", "kg", "F02", "6.28", 0.30, {"OB-201": ["3.2"], "OB-202": ["2.2"]}),
    ("1103", "ACO CA-60 5,0 MM ROLO", "kg", "F02", "6.95", 0.08, {"OB-201": ["3.2"], "OB-202": ["2.2"]}),
    ("1201", "CIMENTO CP II-E-32 SACO 50 KG", "sc", "F03", "36.90", 0.22, {"OB-201": ["4.1", "4.2", "8.1", "9.1"], "OB-202": ["3.1", "5.1"], "OB-203": ["2.1", "3.3"], "OB-198": ["7.1"]}),
    ("1202", "AREIA MEDIA LAVADA", "m³", "F03", "132.00", 0.035, {"OB-201": ["4.1", "4.2", "8.1", "9.1"], "OB-202": ["3.1", "5.1"], "OB-198": ["7.1"]}),
    ("1203", "ARGAMASSA DE ASSENTAMENTO AC-II SACO 20 KG", "sc", "F03", "24.50", 0.32, {"OB-201": ["8.3", "9.2", "9.3"], "OB-202": ["7.2", "6.1"], "OB-203": ["3.3"], "OB-198": ["8.1"]}),
    ("1204", "GESSO EM PO PARA REVESTIMENTO SACO 40 KG", "sc", "F03", "29.80", 0.30, {"OB-201": ["8.2"]}),
    ("1301", "BLOCO CERAMICO VEDACAO 14X19X29 CM", "un", "F04", "1.86", 13.5, {"OB-201": ["4.1"]}),
    ("1302", "BLOCO CERAMICO VEDACAO 9X19X29 CM", "un", "F04", "1.38", 13.5, {"OB-201": ["4.2"]}),
    ("1303", "BLOCO DE CONCRETO VEDACAO 14X19X39 CM", "un", "F04", "3.12", 12.8, {"OB-202": ["3.1"]}),
    ("1401", "ELETRODUTO CORRUGADO PVC 3/4 POL ROLO 50 M", "rl", "F05", "78.50", 0.10, {"OB-201": ["5.1"], "OB-203": ["2.2"]}),
    ("1402", "CABO FLEXIVEL 750V 2,5 MM2 ROLO 100 M", "rl", "F05", "248.00", 0.008, {"OB-201": ["5.2"], "OB-203": ["2.2"]}),
    ("1403", "CAIXA 4X2 PVC PARA EMBUTIR", "un", "F05", "1.95", 1.1, {"OB-201": ["5.1"], "OB-203": ["2.2"]}),
    ("1501", "TUBO PPR PN25 25 MM BARRA 3 M", "br", "F06", "39.80", 0.34, {"OB-201": ["6.1"], "OB-203": ["2.3"]}),
    ("1502", "TUBO PVC ESGOTO SERIE R 100 MM BARRA 6 M", "br", "F06", "118.00", 0.17, {"OB-201": ["6.2"]}),
    ("1601", "PORCELANATO ACETINADO 60X60 CM RETIFICADO", "m²", "F07", "62.90", 1.08, {"OB-201": ["9.2", "9.3"], "OB-198": ["8.1"]}),
    ("1602", "PORCELANATO POLIDO 80X80 CM RETIFICADO", "m²", "F07", "84.60", 1.08, {"OB-201": ["9.3A"]}),
    ("1603", "PORCELANATO TECNICO 120X60 CM FACHADA", "m²", "F07", "118.00", 0.55, {"OB-202": ["6.1", "7.2"]}),
    ("1604", "REVESTIMENTO CERAMICO 33X60 CM PAREDE", "m²", "F07", "41.20", 1.10, {"OB-201": ["8.3"], "OB-203": ["3.3"]}),
    ("1701", "ESQUADRIA ALUMINIO LINHA 25 COM VIDRO (CONFORME PROJETO)", "m²", "F08", "468.00", 1.0, {"OB-201": ["10.1"], "OB-198": []}),
    ("1702", "GUARDA-CORPO VIDRO LAMINADO 8+8 MM COM PERFIL", "m", "F08", "412.00", 1.0, {"OB-201": ["10.3"]}),
    ("1801", "TINTA LATEX ACRILICA PREMIUM BRANCO NEVE LATA 18 L", "lt", "F09", "312.00", 0.0105, {"OB-201": ["11.1"], "OB-202": ["8.1"], "OB-198": ["10.1"]}),
    ("1802", "MASSA CORRIDA PVA LATA 25 KG", "lt", "F09", "64.00", 0.012, {"OB-201": ["11.1"], "OB-202": ["8.1"], "OB-203": ["3.4"], "OB-198": ["10.1"]}),
    ("1803", "TINTA EPOXI BICOMPONENTE CINZA GALAO 3,6 L", "gl", "F09", "248.00", 0.05, {"OB-203": ["3.4"]}),
    ("1901", "MANTA ASFALTICA 4 MM TIPO III ROLO 10 M2", "rl", "F10", "286.00", 0.115, {"OB-201": ["7.1", "EX-01"], "OB-202": ["4.2"]}),
    ("1902", "ARGAMASSA POLIMERICA IMPERMEABILIZANTE CAIXA 18 KG", "cx", "F10", "112.00", 0.22, {"OB-201": ["7.2"]}),
    ("1903", "IMPERMEABILIZANTE CRISTALIZANTE BALDE 18 KG", "bd", "F10", "198.00", 0.12, {"OB-202": ["4.1"]}),
    ("2001", "CHAPA COMPENSADO PLASTIFICADO 18 MM 1,22X2,44 M", "ch", "F11", "168.00", 0.055, {"OB-201": ["3.3"]}),
    ("2002", "PONTALETE EUCALIPTO 7,5X7,5 CM 3 M", "pç", "F11", "21.50", 0.09, {"OB-201": ["3.3"]}),
    ("2101", "MANTA VINILICA HOSPITALAR 2 MM", "m²", "F03", "96.00", 1.06, {"OB-203": ["3.2"]}),
    ("2201", "KIT PORTA PRONTA MADEIRA 80X210 CM COM BATENTE E FECHADURA", "un", "F11", "612.00", 1.0, {"OB-201": ["10.2"]}),
    ("2202", "KIT BACIA COM CAIXA ACOPLADA, CUBA E METAIS CROMADOS", "cj", "F06", "1180.00", 1.0, {"OB-201": ["12.1"], "OB-202": ["9.2"], "OB-203": ["4.2"], "OB-198": ["11.1"]}),
    ("2203", "PORTA CORTA-FOGO P90 90X210 CM COM BARRA ANTIPANICO", "un", "F08", "1890.00", 1.0, {"OB-202": ["9.1"]}),
    ("2204", "PAINEL ACM 4 MM COR BRONZE 1,50X5,00 M", "m²", "F08", "168.00", 0.62, {"OB-202": ["6.1", "6.3"]}),
    ("2205", "VIDRO LAMINADO REFLETIVO 10 MM PARA PELE DE VIDRO", "m²", "F08", "690.00", 1.04, {"OB-202": ["6.2"]}),
    ("2206", "PLACA DRYWALL STANDARD 12,5 MM 1,20X2,40 M", "un", "F03", "48.90", 0.75, {"OB-202": ["3.2", "5.3"], "OB-203": ["2.1", "3.1"]}),
    ("2207", "ARGAMASSA AUTONIVELANTE SACO 25 KG", "sc", "F03", "39.90", 0.9, {"OB-202": ["5.2"]}),
    ("2208", "PLACA PISO ELEVADO 60X60 CM COM PEDESTAL", "m²", "F07", "198.00", 1.02, {"OB-202": ["7.1"]}),
    ("2209", "QUADRO DE DISTRIBUICAO 24 DISJUNTORES MONTADO", "un", "F05", "1480.00", 1.0, {"OB-201": ["5.3"]}),
    ("2210", "TINTA EPOXI PARA PISO CINZA GALAO 3,6 L", "gl", "F09", "268.00", 0.11, {"OB-201": ["11.2"], "OB-202": ["8.2"]}),
]
INS = {i[0]: i for i in INSUMOS}

PEDIDOS, PED_ITENS, NFE, NFE_ITENS = [], [], [], []
pc_no = 4410
COMPRADOR = {"OB-201": "Tatiane Freitas", "OB-202": "Tatiane Freitas", "OB-203": "Patrícia Lima", "OB-198": "Patrícia Lima"}
nfe_seq = {f["code"]: R("nnf", f["code"]).randint(1200, 48000) for f in FORN}


def round_buy(q, un):
    if un in ("un", "sc", "br", "pç", "ch", "rl", "lt", "gl", "cx", "bd"):
        return Decimal(int(q.quantize(Decimal("1"), ROUND_HALF_UP)) or 1)
    if un == "kg":
        return Decimal(int((q / 50).quantize(Decimal("1"), ROUND_HALF_UP)) * 50 or 50)
    return q.quantize(Decimal("0.5"), ROUND_HALF_UP) or Decimal("0.5")


def obra_t(oid, y, m):
    o = OB[oid]
    return (y * 12 + m) - (o["inicio"][0] * 12 + o["inicio"][1])


# Purchase orders: for each site, month and supplier, the materials the executed quantities of the NEXT weeks need.
for (y, m) in PMONTHS:
    for oid, o in OB.items():
        t = obra_t(oid, y, m)
        if t < 0 or t >= o["meses"]:
            continue
        need = defaultdict(lambda: defaultdict(lambda: ZERO))
        for code, desc, un, forn, price, cons, uses in INSUMOS:
            for it in uses.get(oid, []):
                q = EXEC[oid].get(it, {}).get(t, ZERO)
                if it == "9.3A" and (y, m) < (2026, 9):
                    q = ZERO
                if q > 0:
                    need[forn][code] += q * Decimal(str(cons))
        for forn in sorted(need):
            lines = [(c, round_buy(q, INS[c][2])) for c, q in sorted(need[forn].items()) if q > 0]
            if not lines:
                continue
            r = R("pc", oid, y, m, forn)
            # concrete and steel are bought in two calls a month, the rest once
            splits = 2 if forn == "F02" else 1
            for s in range(splits):
                pc_no += 1
                day = 3 + s * 13 + r.randint(0, 4)
                dpc = prev_bd(D(y, m, min(day, 27)))
                pc = f"{pc_no}"
                items = []
                for k, (c, q) in enumerate(lines):
                    qq = round_buy(q / splits, INS[c][2]) if splits > 1 else q
                    items.append({"pc": pc, "seq": k + 1, "insumo": c, "descricao": INS[c][1], "unidade": INS[c][2],
                                  "quantidade": qq, "preco_unitario": Decimal(INS[c][4]),
                                  "total": r2(qq * Decimal(INS[c][4]))})
                PED_ITENS.extend(items)
                PEDIDOS.append({"pc": pc, "data": dpc, "obra": oid, "centro_custo": OB[oid]["sienge_obra"], "fornecedor": forn,
                                "comprador": COMPRADOR[oid], "condicao_pagamento": FO[forn]["condicao_pagamento"],
                                "previsao_entrega": add_bd(dpc, r.randint(2, 6)), "local_entrega": OB[oid]["endereco"],
                                "status": "Atendido", "valor_total": sum(i["total"] for i in items), "nota": ""})
PC = {p["pc"]: p for p in PEDIDOS}
PCI = defaultdict(list)
for i in PED_ITENS:
    PCI[i["pc"]].append(i)

# NF-e trap selection (deterministic picks by supplier and month)


def find_pc(oid, forn, y, m, k=0):
    c = [p for p in PEDIDOS if p["obra"] == oid and p["fornecedor"] == forn and p["data"].year == y and p["data"].month == m]
    return c[k] if len(c) > k else None


TRAP_PC = {}
CONC_ITEM = {"OB-201": "3.1", "OB-202": "2.1", "OB-198": "3.1", "OB-203": ""}
LAJE11 = {"programada": D(2026, 10, 15), "real": D(2026, 10, 21)}
for key, (oid, forn, y, m, k) in {
    "preco_aco": ("OB-202", "F02", 2026, 7, 1),
    "preco_porcelanato": ("OB-201", "F07", 2026, 10, 0),
    "preco_cimento": ("OB-203", "F03", 2026, 8, 0),
    "obra_errada": ("OB-201", "F04", 2026, 9, 0),
    "qtd_maior": ("OB-202", "F03", 2026, 10, 0),
    "cancelada": ("OB-201", "F09", 2026, 10, 0),
}.items():
    p = find_pc(oid, forn, y, m, k)
    assert p, key
    TRAP_PC[p["pc"]] = key

CUF = 31


def mk_nfe(p, d, items, trap="", obra_entrega=None, nota=""):
    f = FO[p["fornecedor"]]
    nfe_seq[f["code"]] += R("nnfstep", p["pc"], d).randint(3, 40)
    nnf = nfe_seq[f["code"]]
    r = R("nfe", p["pc"], nnf)
    serie = 1 if f["code"] not in ("F01",) else 2
    ch = chave_nfe(d, f["cnpj"], serie, nnf, r)
    vprod = sum(i["total"] for i in items)
    frete = r2(vprod * Decimal("0.018")) if f["code"] in ("F03", "F04", "F11") and vprod > 3000 else ZERO
    icms = r2((vprod + frete) * Decimal("0.18")) if f["crt"] == 3 else ZERO
    rec = {"chave": ch, "numero": nnf, "serie": serie, "data_emissao": d, "fornecedor": f["code"], "pc": p["pc"],
           "obra_pc": p["obra"], "obra_entrega": obra_entrega or p["obra"], "valor_produtos": vprod, "frete": frete,
           "icms": icms, "valor_nf": vprod + frete, "status": "autorizada", "substitui": "", "trap": trap, "nota": nota,
           "centro_custo_sienge": OB[p["obra"]]["sienge_obra"]}
    NFE.append(rec)
    for k, i in enumerate(items):
        NFE_ITENS.append({"chave": ch, "seq": k + 1, "insumo": i["insumo"], "descricao": i["descricao"], "unidade": i["unidade"],
                          "quantidade": i["quantidade"], "preco_unitario": i["preco_unitario"], "total": i["total"],
                          "cfop": "5101" if f["code"] in ("F01", "F04", "F08") else "5102", "ncm": NCM.get(i["insumo"][:2], "68109900")})
    return rec


NCM = {"10": "38245000", "11": "72142000", "12": "25232910", "13": "69041000", "14": "39173900", "15": "39172300",
       "16": "69072100", "17": "76101000", "18": "32091010", "19": "68071000", "20": "44123900", "21": "39181000"}

for p in sorted(PEDIDOS, key=lambda x: (x["data"], x["pc"])):
    items = [dict(i) for i in PCI[p["pc"]]]
    r = R("ent", p["pc"])
    d = p["previsao_entrega"] - TD(days=r.randint(0, 1))
    d = prev_bd(d) if d > p["data"] else p["data"]
    trap = TRAP_PC.get(p["pc"], "")
    if trap == "preco_aco":
        for i in items:
            if i["insumo"] == "1101":
                i["preco_unitario"] = Decimal("6.85")
                i["total"] = r2(i["quantidade"] * i["preco_unitario"])
        mk_nfe(p, d, items, trap, nota="preço do aço CA-50 10 mm R$ 6,85/kg na NF-e contra R$ 6,42/kg no pedido")
    elif trap == "preco_porcelanato":
        for i in items:
            if i["insumo"] in ("1601", "1602"):
                i["preco_unitario"] = r2(i["preco_unitario"] * Decimal("1.072"))
                i["total"] = r2(i["quantidade"] * i["preco_unitario"])
        mk_nfe(p, d, items, trap, nota="porcelanato faturado com a nova tabela do fornecedor (+7,2%), sem revisão do pedido")
    elif trap == "preco_cimento":
        for i in items:
            if i["insumo"] == "1201":
                i["preco_unitario"] = Decimal("41.50")
                i["total"] = r2(i["quantidade"] * i["preco_unitario"])
        mk_nfe(p, d, items, trap, nota="cimento a R$ 41,50 o saco contra R$ 36,90 no pedido")
    elif trap == "obra_errada":
        mk_nfe(p, d, items, trap, obra_entrega="OB-202",
               nota="pedido da Pampulha; NF-e com local de entrega na obra Savassi (os blocos foram descarregados lá); "
                    "o Sienge apropriou o custo na Pampulha")
    elif trap == "qtd_maior":
        for i in items:
            if i["insumo"] == "1201":
                i["quantidade"] = i["quantidade"] + 60
                i["total"] = r2(i["quantidade"] * i["preco_unitario"])
        mk_nfe(p, d, items, trap, nota="60 sacos de cimento a mais do que o pedido")
    elif trap == "cancelada":
        a = mk_nfe(p, d, items, trap, nota="NF-e cancelada pelo emitente (erro no endereço) e substituída; as duas foram lançadas e pagas")
        a["status"] = "cancelada"
        b = mk_nfe(p, add_bd(d, 1), [dict(i) for i in PCI[p["pc"]]], "cancelada_substituta", nota="NF-e que substitui a cancelada")
        b["substitui"] = a["chave"]
    elif p["fornecedor"] == "F01":
        # ready-mix concrete: one NF-e per pour (the trucks' delivery tickets go in the additional information)
        oid = p["obra"]
        t = obra_t(oid, p["data"].year, p["data"].month)
        ci = CONC_ITEM[oid]
        fls = FLOORS[oid].get(ci, {}).get(t, []) or ["pilares e vigas"]
        y, m = p["data"].year, p["data"].month
        bds = [x for x in (D(y, m, 1) + TD(days=i) for i in range(31)) if x.month == m and bd(x) and x > p["data"]]
        n = len(fls)
        for k, fl in enumerate(fls):
            dd = bds[min(len(bds) - 1, int((k + 1) * len(bds) / (n + 1)))]
            if oid == "OB-202" and (y, m) == (2026, 10) and k == n - 1:
                dd = LAJE11["real"]
                LAJE11["laje"] = fl
            its = []
            for i in items:
                qq = (i["quantidade"] / n).quantize(Decimal("0.5"), ROUND_HALF_UP) if k < n - 1 else \
                    i["quantidade"] - sum((i["quantidade"] / n).quantize(Decimal("0.5"), ROUND_HALF_UP) for _ in range(n - 1))
                its.append(dict(i, quantidade=qq, total=r2(qq * i["preco_unitario"])))
            rec = mk_nfe(p, dd, its, nota=f"concretagem: {fl}")
            rec["concretagem"] = fl
            if oid == "OB-202" and (y, m) == (2026, 10) and k == n - 1:
                LAJE11["nfe"] = rec["numero"]
                LAJE11["m3"] = its[0]["quantidade"]
    elif p["fornecedor"] == "F02" or len(items) < 3:
        mk_nfe(p, d, items)
    else:
        # two partial deliveries
        h = (len(items) + 1) // 2
        mk_nfe(p, d, items[:h])
        mk_nfe(p, add_bd(d, r.randint(2, 5)), items[h:])

# Emergency purchase without a purchase order (approved in the WhatsApp purchasing group)
_emerg = {"pc": "", "obra": "OB-201", "fornecedor": "F10", "data": D(2026, 9, 9)}
_ei = [{"insumo": "1901", "descricao": INS["1901"][1], "unidade": "rl", "quantidade": Decimal("36"),
        "preco_unitario": Decimal("298.00"), "total": r2(Decimal("36") * Decimal("298.00"))}]
_r = mk_nfe(_emerg, D(2026, 9, 10), _ei, "sem_pedido",
            nota="compra emergencial de manta para o serviço extra ALT-03, combinada no grupo de compras do WhatsApp; sem pedido no Sienge")
_r["pc"] = ""
NFE.sort(key=lambda x: (x["data_emissao"], x["fornecedor"], x["numero"]))

# Concrete for the Savassi slab poured in October: the diary shows rain 14-16/10; poured 21/10 (LAJE11).
assert "laje" in LAJE11, LAJE11

# ---------------------------------------------------------------- subcontractors: monthly measurements and NFS-e received
SUB_SCOPE = {  # subcontractor -> [(obra, items whose executed value they do, share of the item value)]
    "F12": [("OB-202", ["3.2", "5.3"], 0.38), ("OB-201", ["8.2"], 0.40), ("OB-203", ["3.1", "2.1"], 0.36)],
    "F13": [("OB-201", ["5.1", "5.2", "5.3"], 0.30), ("OB-203", ["2.2"], 0.34)],
    "F14": [("OB-201", ["6.1", "6.2", "6.3"], 0.32), ("OB-203", ["2.3", "2.4"], 0.33)],
    "F15": [("OB-201", ["11.1", "11.2"], 0.42), ("OB-202", ["8.1", "8.2"], 0.42), ("OB-198", ["10.1"], 0.40), ("OB-203", ["3.4"], 0.38)],
    "F16": [("OB-201", ["7.1", "7.2", "EX-01"], 0.36), ("OB-202", ["4.1", "4.2"], 0.36)],
    "F19": [("OB-201", ["3.2", "3.3", "4.1", "4.2", "8.1", "9.1"], 0.27), ("OB-202", ["2.2", "2.3", "3.1", "5.1"], 0.27)],
}
NFSE_REC = []
sub_no = {s: R("subno", s).randint(40, 900) for s in SUBS}
for (y, m) in PMONTHS:
    for s in SUBS:
        for oid, its, share in SUB_SCOPE[s]:
            t = obra_t(oid, y, m)
            if t < 0 or t >= OB[oid]["meses"]:
                continue
            val = sum(EXEC[oid].get(it, {}).get(t, ZERO) * bitem(oid, it)["preco_unitario"] for it in its)
            if oid == "OB-203" and it == "3.4":
                pass
            val = r2(val * Decimal(str(share)))
            if val < 1000:
                continue
            sub_no[s] += 1
            r = R("subnf", s, oid, y, m)
            d = add_bd(D(y, m, 25), r.randint(1, 3))
            if d > P1:
                d = P1 if bd(P1) else prev_bd(P1)
            f = FO[s]
            base_inss = r2(val * Decimal("0.70"))  # labour share stated in the subcontract
            inss = r2(base_inss * INSS_RATE)
            iss = r2(val * ISS_RATE)
            trap = ""
            inss_ret = inss
            if s == "F15" and oid == "OB-202" and (y, m) == (2026, 9):
                trap = "sem_retencao_inss"
                inss_ret = ZERO
            liq = val - inss_ret - iss
            NFSE_REC.append({"numero": sub_no[s], "chave": chave_nfse(d, f["cnpj"], sub_no[s], r), "data_emissao": d,
                             "competencia": f"{y}-{m:02d}", "fornecedor": s, "obra": oid, "valor_servicos": val,
                             "base_inss": base_inss, "inss_devido": inss, "inss_retido": inss_ret, "iss_retido": iss,
                             "valor_liquido": liq, "trap": trap,
                             "nota": "NFS-e sem destaque da retenção de 11%; paga pelo valor sem retenção do INSS" if trap else ""})

# ---------------------------------------------------------------- payroll summary (HR-sensitive; only totals reach Sienge)
FOLHA = []
for (y, m) in [(2026, 5)] + PMONTHS:
    r = R("folha", y, m)
    head = 150 - (2 if (y, m) >= (2026, 8) else 0) + (3 if (y, m) >= (2026, 9) else 0) - (5 if (y, m) >= (2026, 11) else 0)
    bruto = r2(Decimal(head) * Decimal(str(r.uniform(4380, 4520))))
    if m == 11:
        bruto += r2(bruto * Decimal("0.5"))  # 1st instalment of the 13th salary is paid in November (cash only)
    inss_emp = r2(bruto * Decimal("0.0845"))
    irrf = r2(bruto * Decimal("0.021"))
    vt = r2(bruto * Decimal("0.012"))
    liquido = bruto - inss_emp - irrf - vt
    adiant = r2((bruto if m != 11 else bruto / Decimal("1.5")) * Decimal("0.40"))
    patronal = r2((bruto if m != 11 else bruto / Decimal("1.5")) * Decimal("0.288"))
    fgts = r2(bruto * Decimal("0.08"))
    FOLHA.append({"competencia": f"{y}-{m:02d}", "empregados": head, "salario_bruto": bruto, "inss_empregados": inss_emp,
                  "irrf": irrf, "desconto_vt": vt, "liquido": liquido, "adiantamento_dia20": adiant,
                  "inss_patronal_rat_terceiros": patronal, "fgts": fgts})
FOL = {f["competencia"]: f for f in FOLHA}

# ---------------------------------------------------------------- accounts payable (Sienge títulos) and payments
CP = []
titulo = [21840]


def add_cp(credor, credor_nome, doc, tipo_doc, emis, venc, bruto, ret, obra, plano, ref, pago=True, data_pag=None,
           valor_pago=None, nota="", parcela="1/1"):
    titulo[0] += 1
    liq = bruto - ret
    dp = data_pag or venc
    if dp > P1:
        pago = False
    CP.append({"titulo": titulo[0], "parcela": parcela, "credor": credor, "credor_nome": credor_nome, "documento": doc,
               "tipo_documento": tipo_doc, "data_emissao": emis, "data_vencimento": venc, "valor_bruto": bruto,
               "retencoes": ret, "valor_liquido": liq, "data_pagamento": dp if pago else None,
               "valor_pago": (valor_pago if valor_pago is not None else liq) if pago else ZERO,
               "obra": obra, "centro_custo": OB[obra]["sienge_obra"] if obra in OB else (1 if obra == "ADM" else ""),
               "plano_financeiro": plano, "ref": ref, "nota": nota})


def terms(cond, emis, r):
    if cond.startswith("28/56"):
        return [(Decimal("0.5"), nbd(emis + TD(days=28))), (Decimal("0.5"), nbd(emis + TD(days=56)))]
    if cond.startswith("30/60/90"):
        return [(Decimal(1) / 3, nbd(emis + TD(days=30))), (Decimal(1) / 3, nbd(emis + TD(days=60))),
                (Decimal(1) / 3, nbd(emis + TD(days=90)))]
    if cond.startswith("30/60"):
        return [(Decimal("0.5"), nbd(emis + TD(days=30))), (Decimal("0.5"), nbd(emis + TD(days=60)))]
    if cond.startswith("30%"):
        return [(Decimal("1"), nbd(emis + TD(days=30)))]
    return [(Decimal("1"), nbd(emis + TD(days=28)))]


PLANO = {"material": "2.01.01 Materiais de construção", "subempreiteiro": "2.01.02 Serviços de terceiros (empreiteiros)",
         "locação": "2.01.03 Locação de equipamentos", "serviço": "3.01.02 Aluguel do escritório"}
for n in NFE:
    f = FO[n["fornecedor"]]
    r = R("cp", n["chave"])
    parts = terms(f["condicao_pagamento"], n["data_emissao"], r)
    acc = ZERO
    for k, (share, venc) in enumerate(parts):
        val = r2(n["valor_nf"] * share) if k < len(parts) - 1 else n["valor_nf"] - acc
        acc += val
        add_cp(f["sienge_credor"], f["razao_social"], f"NF {n['numero']}", "NFE", n["data_emissao"], venc, val, ZERO,
               n["obra_pc"] if n["obra_pc"] else "OB-201", PLANO["material"], n["chave"], parcela=f"{k + 1}/{len(parts)}",
               nota=("NF-e cancelada pelo emitente, lançada e paga" if n["status"] == "cancelada" else ""))
for s in NFSE_REC:
    f = FO[s["fornecedor"]]
    venc = add_bd(s["data_emissao"], 10)
    add_cp(f["sienge_credor"], f["razao_social"], f"NFS-e {s['numero']}", "NFSE", s["data_emissao"], venc, s["valor_servicos"],
           s["inss_retido"] + s["iss_retido"], s["obra"], PLANO["subempreiteiro"], s["chave"])
# Monthly fixed costs
for (y, m) in PMONTHS:
    # scaffolding and formwork rental (Locaminas), split per site
    for oid, amt in [("OB-201", "96400.00"), ("OB-202", "118200.00"), ("OB-198", "9800.00"), ("OB-203", "6200.00")]:
        o = OB[oid]
        t = obra_t(oid, y, m)
        if t < 0 or t >= o["meses"]:
            continue
        val = r2(Decimal(amt) * Decimal(str(R("loc", oid, y, m).uniform(0.94, 1.06))))
        emis = D(y, m, 1)
        add_cp(FO["F17"]["sienge_credor"], FO["F17"]["razao_social"], f"FAT {y % 100}{m:02d}{o['sienge_obra']:02d}",
               "FAT", emis, nbd(D(y, m, 15)), val, ZERO, oid, PLANO["locação"], "")
    for fc, base, plano in [("F20", "74800.00", "2.02.01 Alimentação do pessoal de obra"), ("F21", "13600.00", "2.02.02 Remoção de entulho")]:
        val = r2(Decimal(base) * Decimal(str(R(fc, y, m).uniform(0.9, 1.08))))
        emis = month_end(y, m) if fc == "F20" else D(y, m, 1)
        add_cp(FO[fc]["sienge_credor"], FO[fc]["razao_social"], f"NFS-e {R(fc, 'n').randint(200, 700) + PMONTHS.index((y, m))}",
               "NFSE", emis, nbd(D(*add_months(y, m, 1), 10)) if fc == "F20" else nbd(D(y, m, 10)), val, ZERO, "OB-201", plano, "")
    add_cp(FO["F18"]["sienge_credor"], FO["F18"]["razao_social"], f"ALUGUEL {m:02d}/{y}", "REC", D(y, m, 1), nbd(D(y, m, 5)),
           Decimal("18750.00"), ZERO, "ADM", PLANO["serviço"], "")

# ---------------------------------------------------------------- taxes and payroll payments (by the period)
IMPOSTOS = []


def rev_month(y, m):
    return sum(n["valor_servicos"] for n in NFSE if n["data_emissao"].year == y and n["data_emissao"].month == m)


def add_tax(codigo, nome, comp, venc, valor, obs=""):
    IMPOSTOS.append({"tributo": nome, "codigo_receita": codigo, "competencia": comp, "vencimento": venc, "valor": valor,
                     "pago_em": venc if venc <= P1 else None, "obs": obs})


for (y, m) in [(2026, 5)] + PMONTHS:
    comp = f"{y}-{m:02d}"
    ny, nm = add_months(y, m, 1)
    rev = rev_month(y, m)
    pis = r2(rev * Decimal("0.0065"))
    cof = r2(rev * Decimal("0.03"))
    add_tax("8109", "PIS", comp, prev_bd(D(ny, nm, 25)), pis)
    add_tax("2172", "COFINS", comp, prev_bd(D(ny, nm, 25)), cof)
    fo = FOL[comp]
    inss_ret = sum(n["inss_retido"] for n in NFSE if n["data_emissao"].year == y and n["data_emissao"].month == m)
    dctf = fo["inss_empregados"] + fo["inss_patronal_rat_terceiros"] - inss_ret
    add_tax("1082", "Contribuições previdenciárias (DCTFWeb)", comp, prev_bd(D(ny, nm, 20)), dctf,
            f"INSS dos empregados + patronal/RAT/terceiros, menos R$ {inss_ret} retidos pelos tomadores")
    retsub = sum(s["inss_retido"] for s in NFSE_REC if s["competencia"] == comp)
    if retsub:
        add_tax("1162", "INSS retido de terceiros (DCTFWeb)", comp, prev_bd(D(ny, nm, 20)), retsub)
    add_tax("FGTS", "FGTS Digital", comp, prev_bd(D(ny, nm, 20)), fo["fgts"])
    add_tax("0561", "IRRF sobre salários", comp, prev_bd(D(ny, nm, 20)), fo["irrf"])
    isssub = sum(s["iss_retido"] for s in NFSE_REC if s["competencia"] == comp)
    if isssub:
        add_tax("ISS-RET", "ISS retido de terceiros (DAM PBH)", comp, nbd(D(ny, nm, 10)), isssub)
for (qy, qm, months_q) in [(2026, 7, [(2026, 4), (2026, 5), (2026, 6)]), (2026, 10, [(2026, 7), (2026, 8), (2026, 9)])]:
    rev = sum(rev_month(*x) for x in months_q) if (qy, qm) == (2026, 10) else None
    if rev is None:
        rev = Decimal("10842300.00") + rev_month(2026, 6)  # Apr-May revenue before the period (from the 1st-quarter books)
    base_ir = r2(rev * Decimal("0.08"))
    irpj = r2(base_ir * Decimal("0.15")) + max(ZERO, r2((base_ir - 60000) * Decimal("0.10")))
    csll = r2(r2(rev * Decimal("0.12")) * Decimal("0.09"))
    comp = f"{qy}-T{(qm - 1) // 3}"
    add_tax("2089", "IRPJ Lucro Presumido", comp, last_bd(qy, qm), irpj, f"receita do trimestre R$ {rev}")
    add_tax("2372", "CSLL Lucro Presumido", comp, last_bd(qy, qm), csll, f"receita do trimestre R$ {rev}")
# ISS due by Serra do Ipê itself (Vita Mater Aug NFS-e without withholding): never paid - trap
_n = NF_BY_BM["BM-203-03"]
ISS_PROPRIO_ABERTO = {"nfse": _n["numero"], "valor": _n["iss"], "vencimento": nbd(D(2026, 9, 10)),
                      "obs": "ISS próprio devido porque a NFS-e saiu sem retenção; não há guia paga"}

# ---------------------------------------------------------------- bank account (statement lines)
BANCO = []
OPEN_BAL = Decimal("2184620.37")
# Opening receivables/payables settled in June are already inside NFSE / CP.


def bank(d, hist, doc, valor, ref="", tipo=""):
    BANCO.append({"data": d, "historico": hist, "documento": doc, "valor": valor, "ref": ref, "tipo": tipo})


for rc in RECEB:
    if P0 <= rc["data"] <= P1:
        bank(rc["data"], f"TED RECEBIDA {rc['pagador_extrato']}" if rc["cliente"] != "C3" else f"PIX RECEBIDO {rc['pagador_extrato']}",
             digits(rc["pagador_cnpj"])[:8], rc["valor"], rc["id"], "recebimento")
# accounts payable payments (only payables of the period's documents; opening payables below)
for c in CP:
    if c["data_pagamento"] and P0 <= c["data_pagamento"] <= P1:
        f = next((x for x in FORN if x["sienge_credor"] == c["credor"]), None)
        nm = (f["nome_fantasia"] if f else c["credor_nome"]).upper()
        nm = "".join(ch for ch in __import__("unicodedata").normalize("NFKD", nm) if not __import__("unicodedata").combining(ch))
        if c["tipo_documento"] == "NFSE" or c["tipo_documento"] == "REC":
            hist = f"PIX ENVIADO {nm[:26]}"
        else:
            hist = f"PAG BOLETO {nm[:26]}"
        bank(c["data_pagamento"], hist, str(c["titulo"]), -c["valor_pago"], f"CP {c['titulo']}", "pagamento")
# Opening payables (May 2026 documents due in June): material invoices, subcontractors, rental
OPEN_CP = []
for k, (forn, val, venc) in enumerate([("F01", "214380.40", D(2026, 6, 8)), ("F02", "168220.00", D(2026, 6, 10)),
                                       ("F07", "48610.92", D(2026, 6, 12)), ("F03", "36442.18", D(2026, 6, 15)),
                                       ("F04", "51220.80", D(2026, 6, 19)), ("F15", "84211.30", D(2026, 6, 9)),
                                       ("F13", "61980.12", D(2026, 6, 9)), ("F14", "57440.05", D(2026, 6, 10)),
                                       ("F05", "28904.60", D(2026, 6, 22)), ("F10", "19760.00", D(2026, 6, 26))]):
    f = FO[forn]
    titulo[0] += 1
    rec = {"titulo": 21000 + k * 7 + 3, "parcela": "1/1", "credor": f["sienge_credor"], "credor_nome": f["razao_social"],
           "documento": f"NF {R('opennf', forn).randint(1000, 40000)}" if f["tipo"] == "material" else f"NFS-e {R('opennf', forn).randint(100, 900)}",
           "tipo_documento": "NFE" if f["tipo"] == "material" else "NFSE", "data_emissao": venc - TD(days=28),
           "data_vencimento": nbd(venc), "valor_bruto": Decimal(val), "retencoes": ZERO, "valor_liquido": Decimal(val),
           "data_pagamento": nbd(venc), "valor_pago": Decimal(val), "obra": "OB-201" if k % 2 == 0 else "OB-202",
           "centro_custo": 12 if k % 2 == 0 else 14, "plano_financeiro": PLANO[f["tipo"]], "ref": "saldo inicial 31/05/2026",
           "nota": "título em aberto em 31/05/2026"}
    OPEN_CP.append(rec)
    nm = f["nome_fantasia"].upper()
    nm = "".join(ch for ch in __import__("unicodedata").normalize("NFKD", nm) if not __import__("unicodedata").combining(ch))
    bank(rec["data_pagamento"], ("PIX ENVIADO " if f["tipo"] != "material" else "PAG BOLETO ") + nm[:26], str(rec["titulo"]),
         -rec["valor_pago"], f"CP {rec['titulo']}", "pagamento")
CP = OPEN_CP + CP
for (y, m) in PMONTHS:
    fo_prev = FOL[f"{add_months(y, m, -1)[0]}-{add_months(y, m, -1)[1]:02d}"]
    fo = FOL[f"{y}-{m:02d}"]
    d5 = nth_bd(y, m, 5)
    bank(d5, "PAG SALARIOS LOTE FOLHA", f"FOL{y % 100}{m:02d}", -(fo_prev["liquido"] - fo_prev["adiantamento_dia20"]),
         f"folha {y}-{m:02d} (saldo comp. anterior)", "folha")
    bank(prev_bd(D(y, m, 20)), "PAG SALARIOS LOTE ADIANTAMENTO", f"ADT{y % 100}{m:02d}", -fo["adiantamento_dia20"],
         f"adiantamento {y}-{m:02d}", "folha")
    if m == 11:
        pass
    bank(nth_bd(y, m, 1), "TARIFA PACOTE SERVICOS PJ", "", Decimal("-389.90"), "", "tarifa")
    bank(prev_bd(D(y, m, 12)), "PAG CONTA CONCESSIONARIA CEMIG", "", -r2(Decimal(str(R("cemig", y, m).uniform(14800, 19600)))), "", "concessionária")
    bank(prev_bd(D(y, m, 16)), "PAG CONTA CONCESSIONARIA COPASA", "", -r2(Decimal(str(R("copasa", y, m).uniform(6100, 8900)))), "", "concessionária")
    bank(prev_bd(D(y, m, 7)), "PIX ENVIADO VALE TRANSPORTE BHTRANS CARGA", "", -r2(fo["empregados"] * Decimal("231.00")), "", "benefício")
    bank(prev_bd(D(y, m, 9)), "PAG BOLETO CESTA BASICA MINAS ALIMENTOS", "", -r2(fo["empregados"] * Decimal("184.00")), "", "benefício")
for tx in IMPOSTOS:
    if tx["pago_em"] and P0 <= tx["pago_em"] <= P1:
        if tx["codigo_receita"] == "FGTS":
            hist = "PAG GUIA FGTS DIGITAL GFD"
        elif tx["codigo_receita"] == "ISS-RET":
            hist = "PAG DAM PREFEITURA BELO HORIZONTE"
        else:
            hist = f"PAG DARF {tx['codigo_receita']}"
        bank(tx["pago_em"], hist, tx["competencia"], -tx["valor"], tx["tributo"], "tributo")
BANCO.sort(key=lambda b: (b["data"], 0 if b["valor"] > 0 else 1, b["historico"], b["documento"]))
bal = OPEN_BAL
min_bal = bal
for b in BANCO:
    bal += b["valor"]
    b["saldo"] = bal
    min_bal = min(min_bal, bal)
CLOSE_BAL = bal

# ---------------------------------------------------------------- site diary (RDO) facts
DIARIO = []
RAIN = {}
for d0 in [P0 + TD(days=i) for i in range((P1 - P0).days + 1)]:
    r = R("clima", d0)
    p_rain = {6: 0.02, 7: 0.02, 8: 0.04, 9: 0.10, 10: 0.30, 11: 0.48}[d0.month]
    am = "chuvoso" if r.random() < p_rain * 0.6 else ("nublado" if r.random() < 0.3 else "bom")
    pm = "chuvoso" if r.random() < p_rain else ("nublado" if r.random() < 0.3 else "bom")
    RAIN[d0] = (am, pm)
for d0 in (D(2026, 10, 14), D(2026, 10, 15), D(2026, 10, 16)):
    RAIN[d0] = ("chuvoso", "chuvoso")
STOP = {("OB-203", D(2026, 9, 8) + TD(days=i)) for i in range(10)}  # Vita Mater suspended by the clinic (health inspection)
STOP |= {("OB-201", D(2026, 8, 11)), ("OB-201", D(2026, 8, 12))}  # lack of blocks (supplier truck broke down)

ACT_PHRASES = {}  # filled in by the DATOS generator from the items; the truth keeps items and locations
for oid, o in OB.items():
    ml = month_list(o)
    for d0 in [P0 + TD(days=i) for i in range((P1 - P0).days + 1)]:
        t = obra_t(oid, d0.year, d0.month)
        if t < 0 or t >= o["meses"]:
            continue
        if oid == "OB-198" and d0 > D(2026, 7, 31):
            continue
        if not bd(d0) and not (d0.weekday() == 5 and R("sab", oid, d0).random() < 0.35 and oid in ("OB-201", "OB-202")):
            continue
        r = R("rdo", oid, d0)
        am, pm = RAIN[d0]
        stop = (oid, d0) in STOP
        heavy = am == "chuvoso" and pm == "chuvoso"
        prat = "não" if (stop or (heavy and oid != "OB-203")) else ("parcial" if (am == "chuvoso" or pm == "chuvoso") and oid != "OB-203" else "sim")
        active = [b["item"] for b in BUDGET[oid] if EXEC[oid].get(b["item"], {}).get(t, ZERO) > 0 and b["unidade"] != "mês"]
        if oid == "OB-203" and d0.month == 10:
            active = [a for a in active] + (["3.4"] if "3.4" not in active else [])
        r.shuffle(active)
        acts = sorted(active[:r.randint(2, 4)])
        base_ef = {"OB-201": 58, "OB-202": 61, "OB-203": 18, "OB-198": 14}[oid]
        ef = 0 if stop else base_ef + r.randint(-6, 5) - (10 if d0.weekday() == 5 else 0)
        terc = 0 if stop else {"OB-201": 22, "OB-202": 18, "OB-203": 9, "OB-198": 6}[oid] + r.randint(-4, 4)
        oc = []
        alt = ""
        if stop and oid == "OB-203":
            oc.append("Obra suspensa a pedido da clínica (vistoria da Vigilância Sanitária). Equipe dispensada.")
        if stop and oid == "OB-201":
            oc.append("Falta de bloco cerâmico 14 cm: caminhão do fornecedor quebrado. Equipe de alvenaria remanejada para limpeza.")
        if heavy and oid in ("OB-201", "OB-202"):
            oc.append("Chuva forte durante todo o dia. Serviços externos paralisados.")
        if oid == "OB-202" and d0 == D(2026, 10, 15):
            oc.append(f"Concretagem da laje do {LAJE11['laje']} cancelada por causa da chuva. Concreteira avisada às 6h30.")
        if oid == "OB-202" and d0 == LAJE11["real"]:
            oc.append(f"Concretagem da laje do {LAJE11['laje']}: {LAJE11['m3']} m³ de concreto fck 40 MPa ({int(LAJE11['m3'] / 8 + Decimal('0.99'))} caminhões). Início 7h10, término 15h40.")
        if oid == "OB-201" and D(2026, 8, 3) <= d0 <= D(2026, 10, 23) and d0.weekday() in (1, 3):
            oc.append("Execução dos pontos extras de ar-condicionado e tomadas USB nos apartamentos, conforme solicitação do cliente.")
            alt = "ALT-02"
        if oid == "OB-202" and D(2026, 8, 10) <= d0 <= D(2026, 9, 18) and d0.weekday() == 2:
            oc.append("Montagem do shaft adicional de exaustão (restaurante), conforme pedido da Mantiqueira.")
            alt = "ALT-05"
        if oid == "OB-202" and D(2026, 10, 5) <= d0 <= D(2026, 10, 27) and d0.weekday() in (0, 3):
            oc.append("Reforço da laje do 7º pavimento (academia) com fibra de carbono: equipe terceirizada no local.")
            alt = "ALT-06"
        if oid == "OB-203" and D(2026, 10, 13) <= d0 <= D(2026, 11, 13) and d0.weekday() in (1, 4):
            oc.append("Instalação da manta vinílica condutiva no 1º e 2º pavimentos (centro cirúrgico e hemodinâmica).")
            alt = "ALT-08"
        if oid == "OB-201" and D(2026, 9, 8) <= d0 <= D(2026, 10, 9) and d0.weekday() == 4:
            oc.append("Impermeabilização com manta asfáltica da laje do térreo (serviço extra combinado com a fiscalização).")
            alt = "ALT-03"
        if oid == "OB-203" and D(2026, 9, 21) <= d0 <= D(2026, 9, 30) and d0.weekday() in (0, 2):
            oc.append("Aplicação da argamassa baritada na sala de raio-X.")
            alt = "ALT-07"
        DIARIO.append({"obra": oid, "data": d0, "dia_semana": ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"][d0.weekday()],
                       "clima_manha": am, "clima_tarde": pm, "praticavel": prat, "efetivo_proprio": ef, "efetivo_terceiros": terc,
                       "itens_em_execucao": acts, "ocorrencias": oc, "alt": alt})

# ---------------------------------------------------------------- events (story of the period)
EVENTOS = [
    (D(2026, 5, 12), "Contrato da reforma da Clínica Vita Mater assinado (R$ 2.140.000,00, 6 meses, início em 01/06)"),
    (D(2026, 6, 18), "ALT-01: troca do porcelanato das áreas comuns da Pampulha aprovada no WhatsApp; formalizada no aditivo 3 em 20/08"),
    (D(2026, 7, 9), "ALT-02: pontos extras de ar-condicionado e USB na Pampulha aprovados no WhatsApp (nunca medidos)"),
    (D(2026, 7, 14), "ALT-05: shaft adicional de exaustão no Savassi aprovado no WhatsApp (nunca medido)"),
    (D(2026, 7, 31), "Residencial Alto Buritis: última medição (BM-198-27) e termo de recebimento provisório"),
    (D(2026, 8, 11), "Pampulha parada dois dias por falta de bloco cerâmico"),
    (D(2026, 8, 14), "Aditivo 1 da Vita Mater: blindagem radiológica (R$ 58.000,00)"),
    (D(2026, 8, 20), "Aditivo 3 da Pampulha: porcelanato 80x80 nas áreas comuns (R$ 46.806,00)"),
    (D(2026, 8, 27), "ALT-03: impermeabilização extra da laje do térreo da Pampulha combinada no WhatsApp (medida sem aditivo em outubro)"),
    (D(2026, 9, 2), "ALT-08: manta vinílica condutiva na Vita Mater aprovada no WhatsApp (nunca medida)"),
    (D(2026, 9, 8), "Vita Mater suspende a obra por 10 dias (vistoria da Vigilância Sanitária)"),
    (D(2026, 9, 22), "ALT-09: churrasqueira da cobertura da Pampulha suprimida no WhatsApp"),
    (D(2026, 9, 23), "ALT-06: reforço da laje do 7º pavimento do Savassi aprovado por áudio no WhatsApp (nunca medido)"),
    (D(2026, 9, 30), "Termo de recebimento definitivo do Residencial Alto Buritis"),
    (D(2026, 10, 8), "Aditivo 1 do Savassi: brises em ACM (R$ 187.300,00)"),
    (D(2026, 10, 15), f"Chuva forte cancela a concretagem da laje do {LAJE11['laje']} do Savassi; feita em 21/10 (NF-e {LAJE11['nfe']})"),
    (D(2026, 10, 20), "Ventura devolve a caução do Buritis retendo R$ 85.000,00 por pendências de pós-obra"),
    (D(2026, 10, 27), "Grupo Orvalho avisa por e-mail que vai atrasar o pagamento da medição de outubro da Pampulha"),
    (D(2026, 11, 26), "Medições de novembro: BM-202-15 sem reajuste INCC; BM-201-21 mede a churrasqueira suprimida"),
    (D(2026, 11, 30), "Fim dos dados. BM-203-06 (final da Vita Mater) aguarda aprovação; BM-202-15 aprovado só em 03/12"),
]

# ---------------------------------------------------------------- write tables
os.makedirs(OUT, exist_ok=True)


def dstr(x):
    return str(x) if x else ""


write_json(OUT, "empresa.json", EMPRESA)
write_csv(OUT, "pessoas_extra.csv", EXTRA_PEOPLE)
write_csv(OUT, "clientes.csv", [dict(c, contatos="|".join(f"{a} ({b}) <{e}>" for a, b, e in CLIENT_PEOPLE[c["code"]])) for c in CLIENTES])
write_csv(OUT, "obras.csv", [{
    "id": o["id"], "nome": o["nome"], "apelidos": o["apelidos"], "cliente": o["cliente"], "endereco": o["endereco"], "cep": o["cep"],
    "descricao": o["descricao"], "contrato": o["contrato"], "assinatura": o["assinatura"], "inicio": f"{o['inicio'][0]}-{o['inicio'][1]:02d}",
    "fim_previsto": "{}-{:02d}".format(*add_months(*o["inicio"], o["meses"] - 1)), "meses": o["meses"], "valor_contrato": o["valor"],
    "valor_aditivos": sum(a["valor"] for a in ADITIVOS if a["obra"] == o["id"]), "tipo_empreitada": o["tipo"],
    "materiais_pct": o["materiais_pct"], "inss_retencao_11": o["inss"], "caucao_5pct": o["caucao"],
    "reajuste_incc_base": "{}-{:02d}".format(*o["reajuste_base"]) if o["reajuste_base"] else "",
    "engenheiro": PEOPLE.get(o["engenheiro"]), "mestre": PEOPLE.get(o["mestre"]) or next(p["nome"] for p in EXTRA_PEOPLE if p["id"] == o["mestre"]),
    "sienge_obra": o["sienge_obra"]} for o in OBRAS])
write_csv(OUT, "aditivos.csv", [{k: (v if k != "itens" else "|".join(i[0] for i in v)) for k, v in a.items()} for a in ADITIVOS])
write_csv(OUT, "incc.csv", [{"mes": f"{y}-{m:02d}", "indice": v} for (y, m), v in sorted(INCC.items())])
write_csv(OUT, "orcamento_itens.csv", BUDGET["OB-198"] + BUDGET["OB-201"] + BUDGET["OB-202"] + BUDGET["OB-203"])
write_csv(OUT, "alteracoes.csv", ALTERACOES)
write_csv(OUT, "medicoes.csv", MEDICOES)
write_csv(OUT, "medicoes_itens.csv", MED_ITENS)
write_csv(OUT, "nfse_emitidas.csv", NFSE)
write_csv(OUT, "recebimentos.csv", RECEB)
write_csv(OUT, "fornecedores.csv", FORN)
write_csv(OUT, "insumos.csv", [{"codigo": i[0], "descricao": i[1], "unidade": i[2], "fornecedor": i[3], "preco": i[4]} for i in INSUMOS])
write_csv(OUT, "pedidos_compra.csv", PEDIDOS)
write_csv(OUT, "pedidos_itens.csv", PED_ITENS)
write_csv(OUT, "nfe_recebidas.csv", NFE)
write_csv(OUT, "nfe_itens.csv", NFE_ITENS)
write_csv(OUT, "nfse_recebidas.csv", NFSE_REC)
write_csv(OUT, "contas_pagar.csv", CP)
write_csv(OUT, "impostos.csv", IMPOSTOS)
write_csv(OUT, "folha_resumo.csv", FOLHA)
write_csv(OUT, "banco_movimentos.csv", BANCO)
write_csv(OUT, "diario_obra.csv", DIARIO)
write_csv(OUT, "eventos.csv", [{"fecha": d, "evento": e} for d, e in EVENTOS])

# ---------------------------------------------------------------- key answers
per = [n for n in NFSE if n["no_periodo"]]
missing_alt = [a for a in ALTERACOES if a["aprovada"] and a["valor"] > 0 and not a["medida_em"]]
reaj_nov = MED["BM-202-15"]["valor_devido"] - MED["BM-202-15"]["valor_bruto"]
nf11 = NF_BY_BM["BM-202-11"]
excess_41 = [x for x in MED_ITENS if x["obra"] == "OB-201" and x["item"] == "4.1"][-1]
resumo = {
    "period": [str(P0), str(P1)],
    "revenue_period_nfse": str(sum(n["valor_servicos"] for n in per)),
    "revenue_period_by_obra": {oid: str(sum(n["valor_servicos"] for n in per if n["obra"] == oid)) for oid in OB},
    "nfse_issued_period": len(per),
    "measured_period_by_obra": {oid: str(sum(m["valor_bruto"] for m in MEDICOES if m["obra"] == oid and m["no_periodo"])) for oid in OB},
    "boletins_period": sum(1 for m in MEDICOES if m["no_periodo"]),
    "contract_values": {oid: str(o["valor"] + sum(a["valor"] for a in ADITIVOS if a["obra"] == oid)) for oid, o in OB.items()},
    "whatsapp_changes_not_measured": {"ids": [a["id"] for a in missing_alt], "total": str(sum(a["valor"] for a in missing_alt))},
    "suppressed_item_measured": {"bm": "BM-201-21", "item": "13.2",
                                 "valor_pi": str([x for x in MED_ITENS if x["bm"] == "BM-201-21" and x["item"] == "13.2"][0]["valor_periodo_pi"]),
                                 "valor_com_reajuste": str(r2([x for x in MED_ITENS if x["bm"] == "BM-201-21" and x["item"] == "13.2"][0]["valor_periodo_pi"] * MED["BM-201-21"]["fator_aplicado"]))},
    "reajuste_missing_bm_202_15": str(reaj_nov),
    "inss_overwithheld_nfse": {"nfse": nf11["numero"], "retido": str(nf11["inss_retido"]),
                               "correto": str(r2(r2(nf11["valor_servicos"] * INSS_MO_PCT) * INSS_RATE)),
                               "diferenca": str(nf11["inss_retido"] - r2(r2(nf11["valor_servicos"] * INSS_MO_PCT) * INSS_RATE))},
    "iss_not_withheld": ISS_PROPRIO_ABERTO,
    "masonry_4_1_excess": {"qtd_contratada": str(excess_41["qtd_contratada"]), "qtd_acumulada": str(excess_41["qtd_acumulada"]),
                           "excesso": str(excess_41["qtd_acumulada"] - excess_41["qtd_contratada"]),
                           "valor_pi": str(r2((excess_41["qtd_acumulada"] - excess_41["qtd_contratada"]) * excess_41["preco_unitario"]))},
    "double_measured_202_5_2": {"bm": "BM-202-13", "area": str(FLOOR_AREA_202),
                                "valor_pi": str(r2(FLOOR_AREA_202 * bitem("OB-202", "5.2")["preco_unitario"]))},
    "glosa_201_19": str(GLOSA_201_19),
    "caucao_buritis": {"total": str(CAUC_198_TOTAL), "devolvida": str(CAUC_198_TOTAL - CAUC_198_RETIDA), "retida": str(CAUC_198_RETIDA)},
    "open_receivables_at_end": [{"nfse": n["numero"], "obra": n["obra"], "bm": n["bm"], "saldo": str(n["saldo"]), "status": n["status"]}
                                for n in NFSE if n["saldo"] > 0],
    "measured_not_invoiced_at_end": [m["bm"] for m in MEDICOES if m["no_periodo"] and not m["nfse"]],
    "nfe_count": len(NFE), "nfe_traps": {n["trap"]: n["numero"] for n in NFE if n["trap"]},
    "nfse_received_count": len(NFSE_REC),
    "inss_not_withheld_sub": [{"nfse": s["numero"], "fornecedor": s["fornecedor"], "valor": str(s["inss_devido"])} for s in NFSE_REC if s["trap"]],
    "purchase_orders": len(PEDIDOS),
    "bank_opening": str(OPEN_BAL), "bank_closing": str(CLOSE_BAL), "bank_min": str(min_bal), "bank_lines": len(BANCO),
    "diary_days": len(DIARIO),
    "revenue_2025_est": "≈ 44 M (see ficha)",
    "counts": {k: len(v) for k, v in [("medicoes", MEDICOES), ("medicoes_itens", MED_ITENS), ("nfse_emitidas", NFSE),
                                       ("recebimentos", RECEB), ("pedidos_compra", PEDIDOS), ("nfe_recebidas", NFE),
                                       ("nfse_recebidas", NFSE_REC), ("contas_pagar", CP), ("banco_movimentos", BANCO),
                                       ("diario_obra", DIARIO), ("alteracoes", ALTERACOES)]},
}
resumo["laje_savassi_out"] = {k: str(v) for k, v in LAJE11.items()}
write_json(OUT, "_resumen.json", resumo)
if __name__ == "__main__":
    print(json.dumps(resumo, ensure_ascii=False, indent=1, default=str)[:6000])
