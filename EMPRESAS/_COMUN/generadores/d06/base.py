"""Serra do Ipê (06): ground truth loading, people, formats and shared helpers for the DATOS generator."""
import csv
import datetime as dt
import json
import os
import random
import sys
import unicodedata
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import docs as D  # noqa: E402
from comun import default_root, months, month_end, add_months  # noqa: E402

ROOT = default_root(os.path.join(os.path.dirname(HERE), "x.py"))
CO = os.path.join(ROOT, "06 Construtora Serra do Ipe - Brasil")
V = os.path.join(CO, "_CONTROL", "verdad")
CTRL = os.path.join(CO, "_CONTROL")
DATOS = os.path.join(CO, "DATOS")
MUESTRAS = os.path.join(os.path.dirname(ROOT), "MUESTRAS", "06")

TZ = ZoneInfo("America/Sao_Paulo")
TODAY = dt.date(2026, 12, 7)
Q2 = Decimal("0.01")
ZERO = Decimal("0")


class Out:
    """Where documents go: DATOS for the full run, MUESTRAS/06 for the samples."""
    root = DATOS
    sample = False


def out(*parts):
    return os.path.join(Out.root, *parts)


SIENGE = lambda *p: out("ERP - Sienge", *p)  # noqa: E731
FISCAL = lambda *p: out("Facturacion - NF-e NFS-e", *p)  # noqa: E731
WA = lambda *p: out("Mensajería - WhatsApp", *p)  # noqa: E731
DIARIO = lambda *p: out("Escaneos - Diário de obra", *p)  # noqa: E731
DRIVE = lambda *p: out("Archivos - Google Drive", *p)  # noqa: E731
GMAIL = lambda *p: out("Correo - Gmail", *p)  # noqa: E731
BANCO = lambda *p: out("Banco - Extratos", *p)  # noqa: E731


def R(*keys):
    """Deterministic random generator per item, independent of generation order."""
    return random.Random(D.h("serradoipe", *keys, n=16))


def rows(name):
    with open(os.path.join(V, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dd(s):
    return dt.date.fromisoformat(s) if s else None


def dec(s):
    return Decimal(s or "0")


def money(s):
    return Decimal(s or "0").quantize(Q2, ROUND_HALF_UP)


def brl(x, sign=True):
    return ("R$ " if sign else "") + D.num(x)


def qtd(x, unit=""):
    x = Decimal(str(x))
    if unit in ("un", "pto", "cj", "sc", "br", "pç", "ch", "rl", "lt", "gl", "cx", "bd", "mês") or x == x.to_integral_value():
        if unit in ("vb",):
            return D.num(x, 2)
        return D.num(x, 0) if x == x.to_integral_value() else D.num(x, 2)
    return D.num(x, 2)


def fd(d):
    return d.strftime("%d/%m/%Y") if d else ""


MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]
MESES_AB = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def mes_txt(y, m, cap=False):
    s = f"{MESES[m - 1]} de {y}"
    return s[0].upper() + s[1:] if cap else s


def mes_ano(y, m):
    return f"{MESES[m - 1]}/{y}"


def fecha_longa(d):
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def ascii_up(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch)).upper()


def digits(s):
    return "".join(ch for ch in s if ch.isdigit())


def at(d, h=9, mi=0, s=0):
    return dt.datetime(d.year, d.month, d.day, h, mi, s, tzinfo=TZ)


# ------------------------------------------------------------------ ground truth
EMP = json.load(open(os.path.join(V, "empresa.json"), encoding="utf-8"))
RES = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))
CLI = {r["code"]: r for r in rows("clientes.csv")}
OBRAS = {r["id"]: r for r in rows("obras.csv")}
FORN = {r["code"]: r for r in rows("fornecedores.csv")}
FORN_BY_CREDOR = {r["sienge_credor"]: r for r in FORN.values()}
ORG = {r["id"]: r for r in rows("organigrama.csv")}
EXTRA = {r["id"]: r for r in rows("pessoas_extra.csv")}
ADIT = rows("aditivos.csv")
ALTS = {r["id"]: r for r in rows("alteracoes.csv")}
INCC = {r["mes"]: Decimal(r["indice"]) for r in rows("incc.csv")}
BUDGET = defaultdict(list)
for _b in rows("orcamento_itens.csv"):
    BUDGET[_b["obra"]].append(_b)
MED = rows("medicoes.csv")
MED_BY = {m["bm"]: m for m in MED}
MEDI = defaultdict(list)
for _m in rows("medicoes_itens.csv"):
    MEDI[_m["bm"]].append(_m)
NFSE = rows("nfse_emitidas.csv")
NFSE_BY_NUM = {n["numero"]: n for n in NFSE}
NFSE_BY_BM = {n["bm"]: n for n in NFSE}
RECEB = rows("recebimentos.csv")
PEDIDOS = rows("pedidos_compra.csv")
PC = {p["pc"]: p for p in PEDIDOS}
PCI = defaultdict(list)
for _i in rows("pedidos_itens.csv"):
    PCI[_i["pc"]].append(_i)
NFE = rows("nfe_recebidas.csv")
NFE_BY_CH = {n["chave"]: n for n in NFE}
NFEI = defaultdict(list)
for _i in rows("nfe_itens.csv"):
    NFEI[_i["chave"]].append(_i)
NFSE_REC = rows("nfse_recebidas.csv")
CP = rows("contas_pagar.csv")
IMPOSTOS = rows("impostos.csv")
BANK = rows("banco_movimentos.csv")
DIARIO_ROWS = rows("diario_obra.csv")
EVENTOS = rows("eventos.csv")
INSUMOS = {r["codigo"]: r for r in rows("insumos.csv")}
P0, P1 = dd(EMP["data_period"][0]), dd(EMP["data_period"][1])
PMONTHS = months(P0.year, P0.month, P1.year, P1.month)

CNPJ = EMP["cnpj"]
CNPJ_N = digits(CNPJ)
RAZAO = EMP["razao_social"]
IM = EMP["inscricao_municipal"]
DOMAIN = EMP["email_domain"]
END = f"{EMP['endereco']}, {EMP['cidade']} - {EMP['uf']}, CEP {EMP['cep']}"
TEL = EMP["telefone"]
BANK_NAME = EMP["banco"]["nome"]
AG, CC = EMP["banco"]["agencia"], EMP["banco"]["conta"]


def item_of(oid, it):
    return next(b for b in BUDGET[oid] if b["item"] == it)


def obra_short(oid):
    return {"OB-198": "Buritis", "OB-201": "Pampulha", "OB-202": "Savassi", "OB-203": "Vita Mater"}[oid]


# ------------------------------------------------------------------ people
def _slug(name):
    s = unicodedata.normalize("NFKD", name.lower()).encode("ascii", "ignore").decode()
    return s.replace(" ", ".")


def person(pid):
    if pid in ORG:
        o = ORG[pid]
        name, title = o["name"], o["title_local"]
    else:
        o = EXTRA[pid]
        name, title = o["nome"], o["funcao"]
    parts = name.split()
    email = f"{_slug(parts[0])}.{_slug(parts[-1])}@{DOMAIN}"
    r = R("tel", pid)
    cel = f"+55 31 9{r.randint(8100, 9999)}-{r.randint(1000, 9999)}"
    return {"id": pid, "name": name, "first": parts[0], "last": parts[-1], "title": title, "email": email, "cel": cel}


PEOPLE = {pid: person(pid) for pid in list(ORG) + list(EXTRA)}
FIN = "financeiro@" + DOMAIN
COMPRAS = "compras@" + DOMAIN
MEDICOES = "medicoes@" + DOMAIN


def P(pid):
    return PEOPLE[pid]


def firma(pid, box=None):
    p = PEOPLE[pid]
    mail = box or p["email"]
    return (f"{p['name']}\n{p['title']}\nConstrutora Serra do Ipê Ltda.\n{TEL} | {p['cel']}\n{mail}\n"
            f"Rua Prof. Antônio Aleixo, 755, sl. 902 - Lourdes - Belo Horizonte/MG")


# client contacts parsed from clientes.csv: "Name (role) <email>"
CLIENT_PEOPLE = {}
for _c, _r in CLI.items():
    lst = []
    for part in _r["contatos"].split("|"):
        name, rest = part.split(" (", 1)
        role, mail = rest.rsplit(") <", 1)
        lst.append({"name": name, "role": role, "email": mail.rstrip(">"), "first": name.replace("Dra. ", "").split()[0]})
    CLIENT_PEOPLE[_c] = lst


def cphone(name):
    r = R("ctel", name)
    return f"+55 31 9{r.randint(8100, 9999)}-{r.randint(1000, 9999)}"


def fmt_cnpj(s):
    s = digits(s)
    return f"{s[:2]}.{s[2:5]}.{s[5:8]}/{s[8:12]}-{s[12:]}"


def write_doc_index(name, rows_, fields=None):
    """Append-free writer for the *_documentos.csv tables in verdad (only in the full run)."""
    if Out.sample:
        return
    sys.path.insert(0, os.path.dirname(HERE))
    from comun import write_csv
    write_csv(V, name, rows_, fields)


def rel(path):
    return os.path.relpath(path, Out.root)
