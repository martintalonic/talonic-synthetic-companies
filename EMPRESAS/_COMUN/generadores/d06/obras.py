"""Google Drive / Obras and Orçamentos: physical-financial schedules (monthly revisions), budget revisions, monthly
photo reports sent to the clients and the site photos."""
import datetime as dt
import io
import os
import tempfile
from collections import OrderedDict, defaultdict
from decimal import Decimal, ROUND_HALF_UP

from reportlab.lib.units import mm
from reportlab.platypus import Image as RLImage, Spacer, Table, TableStyle, PageBreak

from comun import months, add_months
from . import fotos
from .base import (D, Out, DRIVE, OBRAS, BUDGET, MED, MEDI, PMONTHS, P0, P1, R, dd, dec, money, brl, fd, MESES,
                   MESES_AB, ZERO, DIARIO_ROWS, P, item_of, obra_short, RES)
from .letterhead import on_page_factory
from .medicoes import OBRA_DIR, ENG

EXT_LABEL = {"OB-201": "RESIDENCIAL MIRANTE DA PAMPULHA", "OB-202": "SAVASSI CORPORATE", "OB-203": "",
             "OB-198": "RESIDENCIAL ALTO BURITIS"}


def obra_months(oid):
    o = OBRAS[oid]
    y, m = int(o["inicio"][:4]), int(o["inicio"][5:])
    return [f"{a}-{b:02d}" for a, b in months(y, m, *add_months(y, m, int(o["meses"]) - 1))]


def plan_shares(a, b):
    w = list(range(a, b + 1))
    if len(w) == 1:
        return {a: Decimal("1")}
    k = len(w)
    raw = [1 + 1.6 * (1 - abs((i - (k - 1) / 2) / ((k - 1) / 2 or 1))) for i in range(k)]
    s = sum(raw)
    return {w[i]: Decimal(str(raw[i] / s)) for i in range(k)}


def plan_by_stage(oid):
    """Planned value (initial prices) per stage and month, from the item windows of the contract budget (baseline)."""
    ms = obra_months(oid)
    T = len(ms)
    out = OrderedDict()
    for b in BUDGET[oid]:
        if b["origem"] != OBRAS[oid]["contrato"]:
            continue
        a_, b_ = int(b["janela_ini"]), min(int(b["janela_fim"]), T - 1)
        tot = money(b["total"])
        sh = plan_shares(a_, b_) if b["unidade"] != "mês" else {t: Decimal(1) / T for t in range(T)}
        e = out.setdefault(b["etapa"], {})
        for t, s in sh.items():
            e[ms[t]] = e.get(ms[t], ZERO) + (tot * s).quantize(Decimal("0.01"), ROUND_HALF_UP)
    return out, ms


def actual_by_stage(oid, upto):
    out = defaultdict(lambda: defaultdict(lambda: ZERO))
    for m in MED:
        if m["obra"] != oid or m["mes"] > upto:
            continue
        for x in MEDI[m["bm"]]:
            b = item_of(oid, x["item"])
            out[b["etapa"]][m["mes"]] += money(x["valor_periodo_pi"])
    return out


# ------------------------------------------------------------------ schedules (monthly revisions)
REV0 = {"OB-201": 9, "OB-202": 4, "OB-203": 0, "OB-198": 17}


def cronograma(oid, ym, rev):
    o = OBRAS[oid]
    plan, ms = plan_by_stage(oid)
    act = actual_by_stage(oid, ym)
    total = sum(sum(v.values()) for v in plan.values())
    hdr = ["Etapa", "Valor (R$)", "%"] + [f"{MESES_AB[int(x[5:]) - 1]}/{x[2:4]}" for x in ms]
    fis = [["CRONOGRAMA FÍSICO-FINANCEIRO - " + o["nome"].upper()], [f"Revisão {rev:02d} - atualizado com a medição de {MESES[int(ym[5:]) - 1]}/{ym[:4]}"],
           [f"Contrato {o['contrato']} - valores a preços iniciais"], [], hdr]
    for et, vals in plan.items():
        tot = sum(vals.values())
        fis.append([et, tot, (tot / total * 100).quantize(Decimal("0.01"))] + [
            ((vals.get(x, ZERO) / tot) * 100).quantize(Decimal("0.1")) if tot and vals.get(x) else None for x in ms])
    fis.append(["TOTAL PREVISTO (R$)", total, Decimal("100")] + [sum(v.get(x, ZERO) for v in plan.values()) for x in ms])
    acc = ZERO
    row_acc = ["PREVISTO ACUMULADO (%)", None, None]
    for x in ms:
        acc += sum(v.get(x, ZERO) for v in plan.values())
        row_acc.append((acc / total * 100).quantize(Decimal("0.01")))
    fis.append(row_acc)
    racc, acc = ["REALIZADO ACUMULADO (%) - medições", None, None], ZERO
    for x in ms:
        if x <= ym:
            acc += sum(v.get(x, ZERO) for v in act.values())
            racc.append((acc / total * 100).quantize(Decimal("0.01")))
        else:
            racc.append(None)
    fis.append(racc)
    pxr = [["Mês", "Previsto no mês (R$)", "Medido no mês (R$, PI)", "Desvio (R$)", "Previsto acumulado (R$)", "Medido acumulado (R$)"]]
    pa = ma = ZERO
    for x in ms:
        pv = sum(v.get(x, ZERO) for v in plan.values())
        mv = sum(v.get(x, ZERO) for v in act.values()) if x <= ym else None
        pa += pv
        if mv is not None:
            ma += mv
        pxr.append([f"{MESES_AB[int(x[5:]) - 1]}/{x[:4]}", pv, mv, (mv - pv) if mv is not None else None, pa, ma if mv is not None else None])
    sheets = [{"name": "Cronograma", "rows": fis, "bold_rows": [0, 4], "freeze": "D6", "widths": {"A": 34, "B": 15},
               "formats": {1: "#,##0.00"}},
              {"name": "Previsto x Realizado", "rows": pxr, "formats": {k: "#,##0.00" for k in range(1, 6)}}]
    if oid == "OB-202":
        sheets.append({"name": "Concretagens", "rows": concretagens(ym), "widths": {"A": 18, "B": 14, "C": 14, "D": 40}})
    return sheets


def concretagens(ym):
    """Savassi slab-pour plan as kept in the schedule (planned dates; the revision after the pour shows the real date)."""
    from .base import NFE
    rows = [["Laje", "Data programada", "Data realizada", "Observação"]]
    pours = [n for n in NFE if n["fornecedor"] == "F01" and n["obra_pc"] == "OB-202"]
    laje = RES["laje_savassi_out"]
    for n in sorted(pours, key=lambda x: x["data_emissao"]):
        fl = n["nota"].replace("concretagem: ", "")
        real = dd(n["data_emissao"])
        prog = real
        obs = ""
        if n["numero"] == laje["nfe"]:
            prog = dd(laje["programada"])
        if real.strftime("%Y-%m") > ym:
            rows.append([fl, prog, None, "programada"])
        elif real.strftime("%Y-%m") == ym and ym == "2026-10":
            rows.append([fl, prog, prog, obs])  # the October revision was closed on the 25th with the planned date
        else:
            rows.append([fl, prog, real, obs])
    return rows


def cron_path(oid, rev):
    nm = {"OB-201": f"Cronograma fisico-financeiro Mirante Pampulha rev{rev:02d}.xlsx",
          "OB-202": f"Cronograma Savassi Corporate - REV {rev:02d}.xlsx",
          "OB-203": f"cronograma vita mater rev{rev}.xlsx",
          "OB-198": f"Cronograma físico-financeiro Alto Buritis rev{rev:02d}.xlsx"}[oid]
    return DRIVE("Obras", OBRA_DIR[oid], "Cronograma", nm)


# ------------------------------------------------------------------ budget revisions
def orcamento_revs(oid):
    o = OBRAS[oid]
    base = [b for b in BUDGET[oid] if b["origem"] == o["contrato"]]
    revs = [(0, "Proposta comercial", dd(o["assinatura"]) - dt.timedelta(days=40), 1.035, base),
            (1, "Planilha contratual", dd(o["assinatura"]), 1.0, base)]
    ads = [b for b in BUDGET[oid] if b["origem"].startswith("AD-") and b["origem"]]
    if ads:
        from .base import ADIT
        last = max(dd(a["data"]) for a in ADIT if a["obra"] == oid and any(b["origem"] == a["id"] for b in ads))
        revs.append((2, "Planilha contratual com aditivos", last, 1.0, base + ads))
    return revs


def orcamento_xlsx(oid, rev, label, when, k, items):
    o = OBRAS[oid]
    rows = [[f"ORÇAMENTO - {o['nome'].upper()}"], [f"Revisão {rev} - {label} - data-base {o['reajuste_incc_base'] or '2026-05'}"],
            ["Orçamentista: Gustavo Ribeiro"], [],
            ["Item", "Descrição", "Un.", "Quantidade", "Custo unit. (R$)", "BDI", "Preço unit. (R$)", "Preço total (R$)"]]
    tot = ZERO
    r = R("bdi", oid)
    bdi = Decimal(str(round(r.uniform(0.235, 0.265), 4)))
    for b in items:
        pu = (money(b["preco_unitario"]) * Decimal(str(k))).quantize(Decimal("0.01"))
        q = dec(b["quantidade"])
        t = (pu * q).quantize(Decimal("0.01"))
        tot += t
        rows.append([b["item"], b["descricao"], b["unidade"], q, (pu / (1 + bdi)).quantize(Decimal("0.01")), bdi, pu, t])
    rows.append(["", "TOTAL", "", None, None, None, None, tot])
    bdi_rows = [["Composição do BDI", "%"], ["Administração central", Decimal("4.00")], ["Seguros e garantias", Decimal("0.80")],
                ["Riscos", Decimal("1.27")], ["Despesas financeiras", Decimal("1.23")], ["Lucro", Decimal("7.40")],
                ["Tributos (PIS, COFINS, ISS, IRPJ e CSLL presumidos)", Decimal("8.65")],
                ["BDI resultante (fórmula TCU)", (bdi * 100).quantize(Decimal("0.01"))]]
    nm = {"OB-201": f"Orçamento Pampulha rev{rev}.xlsx", "OB-202": f"ORC_SAVASSI_CORPORATE_R{rev}.xlsx",
          "OB-203": f"Orcamento Vita Mater - rev {rev}.xlsx", "OB-198": f"Orçamento Alto Buritis rev{rev}.xlsx"}[oid]
    path = DRIVE("Orçamentos", OBRA_DIR[oid], nm)
    D.xlsx(path, [{"name": "Planilha", "rows": rows, "bold_rows": [0, 4], "freeze": "A6", "widths": {"B": 70},
                   "formats": {3: "#,##0.00", 4: "#,##0.00", 5: "0.00%", 6: "#,##0.00", 7: "#,##0.00"}},
                  {"name": "BDI", "rows": bdi_rows, "widths": {"A": 50}}], creator="Gustavo Ribeiro", when=when)
    return path


# ------------------------------------------------------------------ photos and photo reports
def floors_done(oid, ym):
    tot = int(OBRAS[oid]["meses"])
    T = obra_months(oid).index(ym) if ym in obra_months(oid) else tot - 1
    from .base import BUDGET as B
    lv = {"OB-201": 20, "OB-202": 17, "OB-198": 15, "OB-203": 4}[oid]
    conc = {"OB-201": "3.1", "OB-202": "2.1", "OB-198": "3.1"}.get(oid)
    if not conc:
        return lv, lv
    acc = ZERO
    for m in MED:
        if m["obra"] == oid and m["mes"] <= ym:
            for x in MEDI[m["bm"]]:
                if x["item"] == conc:
                    acc += dec(x["qtd_periodo"])
    q = dec(item_of(oid, conc)["quantidade"])
    return max(1, int(lv * acc / q)), lv


def site_photo(oid, d, k):
    ym = d.strftime("%Y-%m")
    rainy = any(r["obra"] == oid and r["data"] == d.isoformat() and "chuvoso" in (r["clima_manha"], r["clima_tarde"])
                for r in DIARIO_ROWS)
    seed = ("foto", oid, d, k)
    kinds = ["ext", "alvenaria", "eletrica", "piso", "laje", "pintura", "drywall"]
    rr = R(*seed)
    if oid == "OB-203":
        kind = rr.choice(["eletrica", "piso", "pintura", "drywall", "drywall"])
    else:
        kind = "ext" if k == 0 else rr.choice(kinds)
    if kind == "ext":
        fdn, lv = floors_done(oid, ym)
        return fotos.exterior(seed, floors_done=fdn, floors_total=lv, rainy=rainy, crane=oid != "OB-198", label=EXT_LABEL[oid]), kind
    return fotos.interior(seed, kind=kind), kind


def photo_days(oid, y, m):
    days = sorted({dd(r["data"]) for r in DIARIO_ROWS if r["obra"] == oid and r["data"][:7] == f"{y}-{m:02d}" and r["efetivo_proprio"] != "0"})
    if not days:
        return []
    rr = R("pdays", oid, y, m)
    n = min(len(days), {"OB-201": 5, "OB-202": 5, "OB-203": 4, "OB-198": 3}[oid])
    return sorted(rr.sample(days, n))


def build_photos(oid, y, m):
    out = []
    for k, d in enumerate(photo_days(oid, y, m)):
        im, kind = site_photo(oid, d, k)
        r = R("ptime", oid, d, k)
        when = dt.datetime(d.year, d.month, d.day, r.randint(7, 16), r.randint(0, 59), r.randint(0, 59))
        name = when.strftime("%Y%m%d_%H%M%S") + ".jpg"
        path = DRIVE("Obras", OBRA_DIR[oid], "Fotos", f"{y}-{m:02d}", name)
        D.write_bytes(path, fotos.jpeg_bytes(im, quality=80, exif_dt=when))
        out.append((path, d, kind, im))
    return out


CAPTION = {"ext": "Vista geral da obra", "alvenaria": "Alvenaria de vedação em execução", "eletrica": "Infraestrutura elétrica embutida",
           "piso": "Assentamento de piso", "laje": "Armação da laje antes da concretagem", "pintura": "Pintura em andamento",
           "drywall": "Fechamentos em drywall"}


def relatorio_fotografico(oid, y, m, photos):
    o = OBRAS[oid]
    S = D.styles(9)
    st = [D.P(f"RELATÓRIO FOTOGRÁFICO MENSAL - {MESES[m - 1].upper()}/{y}", "h1", S), D.P(o["nome"], "b", S),
          D.P(f"Contrato {o['contrato']} - Responsável técnico: {P(ENG[oid])['name']}", "n", S), Spacer(1, 4 * mm)]
    cells = []
    for path, d, kind, im in photos:
        buf = io.BytesIO()
        im.resize((640, 480)).save(buf, "JPEG", quality=70)
        buf.seek(0)
        img = RLImage(buf, width=82 * mm, height=61.5 * mm)
        cells.append([img, D.P(f"{fd(d)} - {CAPTION[kind]}", "s", S)])
    grid = []
    for i in range(0, len(cells), 2):
        pair = cells[i:i + 2]
        grid.append([p[0] for p in pair] + ([""] if len(pair) == 1 else []))
        grid.append([p[1] for p in pair] + ([""] if len(pair) == 1 else []))
    if grid:
        t = Table(grid, colWidths=[86 * mm, 86 * mm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        st.append(t)
    mrow = next((x for x in MED if x["obra"] == oid and x["mes"] == f"{y}-{m:02d}"), None)
    if mrow:
        st.append(Spacer(1, 4 * mm))
        st.append(D.P(f"Avanço físico-financeiro acumulado (BM {int(mrow['numero']):02d}): {D.num(dec(mrow['pct_fisico']))}%.", "n", S))
    nm = {"OB-201": f"Relatorio fotografico Pampulha {MESES_AB[m - 1]}-{y}.pdf", "OB-202": f"RF Savassi Corporate {m:02d}-{y}.pdf",
          "OB-203": f"Fotos reforma Vita Mater - {MESES[m - 1]}.pdf", "OB-198": f"Relatório fotográfico Buritis {m:02d}.{y}.pdf"}[oid]
    path = DRIVE("Obras", OBRA_DIR[oid], "Relatórios fotográficos", nm)
    D.build_pdf(path, st, title=nm, author=P(ENG[oid])["name"], creator="Microsoft Word",
                on_page=on_page_factory("Relatório fotográfico"), margins=(18, 18, 28, 18), page_numbers="Página {p}")
    return path


def active(oid, y, m):
    return f"{y}-{m:02d}" in obra_months(oid) and not (oid == "OB-198" and (y, m) > (2026, 7))


def run():
    docs = []
    obras = list(OBRAS)
    pm = PMONTHS
    if Out.sample:
        obras = ["OB-202"]
        pm = [(2026, 10)]
    for oid in obras:
        r0 = REV0[oid]
        for k, (y, m) in enumerate(pm):
            if not active(oid, y, m):
                continue
            rev = r0 + (k if not Out.sample else 4) + 1
            p = cron_path(oid, rev)
            D.xlsx(p, cronograma(oid, f"{y}-{m:02d}", rev), creator=P(ENG[oid])["name"], when=dt.date(y, m, 27) if m != 11 else dt.date(2026, 11, 27))
            docs.append({"tipo": "cronograma", "obra": oid, "path": p})
            ph = build_photos(oid, y, m)
            docs += [{"tipo": "foto", "obra": oid, "path": x[0]} for x in ph]
            if ph:
                docs.append({"tipo": "relatorio_fotografico", "obra": oid, "path": relatorio_fotografico(oid, y, m, ph)})
        for rev, label, when, kk, items in (orcamento_revs(oid) if not Out.sample else orcamento_revs(oid)[-1:]):
            docs.append({"tipo": "orcamento", "obra": oid, "path": orcamento_xlsx(oid, rev, label, when, kk, items)})
    return docs
