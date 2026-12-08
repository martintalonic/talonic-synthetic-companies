"""Bank statements (fictional Banco Inconfidência): monthly PDF from internet banking and the OFX file."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer

from .base import D, Out, BANCO, BANK, PMONTHS, RAZAO, CNPJ, AG, CC, R, dd, money, fd, MESES, ascii_up, digits
from comun import month_end

OPEN = None


def lines_by_month():
    out = defaultdict(list)
    for b in BANK:
        out[b["data"][:7]].append(b)
    return out


def opening(ym):
    from .base import RES
    bal = money(RES["bank_opening"])
    for b in BANK:
        if b["data"][:7] < ym:
            bal = money(b["saldo"])
    return bal


def doc_no(b, k):
    if b["documento"]:
        return b["documento"][:10]
    return f"{R('bdoc', b['data'], k).randint(100000, 999999)}"


def pdf(y, m, rows):
    ym = f"{y}-{m:02d}"
    S = D.styles(7.8)
    bal0 = opening(ym)

    def on_page(c, doc):
        w, h = doc.pagesize
        c.setFillColor(colors.HexColor("#5B1F2E"))
        c.rect(0, h - 22 * mm, w, 22 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(16 * mm, h - 13 * mm, "INCONFIDÊNCIA")
        c.setFont("Helvetica", 7)
        c.drawString(16 * mm, h - 17.5 * mm, D.safe("Banco Inconfidência S.A. - Internet Banking Empresas"))
        c.drawRightString(w - 16 * mm, h - 13 * mm, D.safe(f"Emitido em 01/{(m % 12) + 1:02d}/{y + (1 if m == 12 else 0)} 08:12"))
        c.setFillColor(colors.HexColor("#555555"))
        c.setFont("Helvetica", 6)
        c.drawString(16 * mm, 11 * mm, D.safe("SAC 0800 709 4471 - Ouvidoria 0800 709 4472 - Deficientes auditivos 0800 709 4473"))
        c.setFillColor(colors.black)

    st = [D.P("Extrato de conta corrente", "h1", S),
          D.kv_table([("Cliente", RAZAO.upper()), ("CNPJ", CNPJ), ("Agência / Conta", f"{AG} / {CC}"),
                      ("Período", f"01/{m:02d}/{y} a {fd(month_end(y, m))}")], [30 * mm, 120 * mm], font_size=8, S=S),
          Spacer(1, 4 * mm)]
    tab = [["Data", "Histórico", "Documento", "Valor (R$)", "Saldo (R$)"], [fd(dt.date(y, m, 1)), "SALDO ANTERIOR", "", "", D.num(bal0)]]
    for k, b in enumerate(rows):
        v = money(b["valor"])
        tab.append([fd(dd(b["data"])), b["historico"], doc_no(b, k), D.num(v) + (" C" if v > 0 else " D"), D.num(money(b["saldo"]))])
    tab.append(["", "SALDO FINAL", "", "", D.num(money(rows[-1]["saldo"]) if rows else bal0)])
    st.append(D.table(tab, [18 * mm, 92 * mm, 22 * mm, 26 * mm, 26 * mm], right=(3, 4), font_size=7, S=S, zebra=True,
                      bold_rows=(1, len(tab) - 1), grid=False))
    cred = sum(money(b["valor"]) for b in rows if money(b["valor"]) > 0)
    deb = -sum(money(b["valor"]) for b in rows if money(b["valor"]) < 0)
    st.append(Spacer(1, 4 * mm))
    st.append(D.kv_table([("Total de créditos", D.num(cred)), ("Total de débitos", D.num(deb)),
                          ("Limite da conta garantida", "2.000.000,00"), ("Saldo disponível", D.num(money(rows[-1]["saldo"]) if rows else bal0))],
                         [45 * mm, 40 * mm], font_size=8, S=S))
    path = BANCO(f"Extrato Inconfidencia {m:02d}-{y}.pdf")
    D.build_pdf(path, st, title=f"Extrato {m:02d}/{y}", author="Banco Inconfidencia", creator="IB Empresas",
                on_page=on_page, margins=(16, 16, 28, 18), page_numbers="Página {p} de {n}")
    return path


def ofx(y, m, rows):
    ym = f"{y}-{m:02d}"
    end = month_end(y, m)
    out = ["OFXHEADER:100", "DATA:OFXSGML", "VERSION:102", "SECURITY:NONE", "ENCODING:USASCII", "CHARSET:1252",
           "COMPRESSION:NONE", "OLDFILEUID:NONE", "NEWFILEUID:NONE", "", "<OFX>", "<SIGNONMSGSRSV1>", "<SONRS>", "<STATUS>",
           "<CODE>0", "<SEVERITY>INFO", "</STATUS>", f"<DTSERVER>{(end + dt.timedelta(days=1)).strftime('%Y%m%d')}081200[-3:BRT]",
           "<LANGUAGE>POR", "</SONRS>", "</SIGNONMSGSRSV1>", "<BANKMSGSRSV1>", "<STMTTRNRS>", "<TRNUID>1001", "<STATUS>",
           "<CODE>0", "<SEVERITY>INFO", "</STATUS>", "<STMTRS>", "<CURDEF>BRL", "<BANKACCTFROM>", "<BANKID>739",
           f"<BRANCHID>{digits(AG)[:4]}", f"<ACCTID>{digits(CC)}", "<ACCTTYPE>CHECKING", "</BANKACCTFROM>", "<BANKTRANLIST>",
           f"<DTSTART>{y}{m:02d}01000000[-3:BRT]", f"<DTEND>{end.strftime('%Y%m%d')}235959[-3:BRT]"]
    for k, b in enumerate(rows):
        v = money(b["valor"])
        d = dd(b["data"])
        out += ["<STMTTRN>", f"<TRNTYPE>{'CREDIT' if v > 0 else 'DEBIT'}", f"<DTPOSTED>{d.strftime('%Y%m%d')}000000[-3:BRT]",
                f"<TRNAMT>{v:.2f}", f"<FITID>{d.strftime('%Y%m%d')}{k + 1:04d}{D.h('fit', b['data'], b['historico'], k, n=6).upper()}",
                f"<CHECKNUM>{doc_no(b, k)}", f"<MEMO>{ascii_up(b['historico'])}", "</STMTTRN>"]
    bal = money(rows[-1]["saldo"]) if rows else opening(ym)
    out += ["</BANKTRANLIST>", "<LEDGERBAL>", f"<BALAMT>{bal:.2f}", f"<DTASOF>{end.strftime('%Y%m%d')}235959[-3:BRT]",
            "</LEDGERBAL>", "</STMTRS>", "</STMTTRNRS>", "</BANKMSGSRSV1>", "</OFX>"]
    path = BANCO(f"Extrato_{digits(AG)}_{digits(CC)}_{y}{m:02d}.ofx")
    D.write_bytes(path, ("\r\n".join(out) + "\r\n").encode("cp1252"))
    return path


def run():
    docs = []
    lb = lines_by_month()
    pm = PMONTHS if not Out.sample else [(2026, 10)]
    for (y, m) in pm:
        rows = lb.get(f"{y}-{m:02d}", [])
        docs.append({"mes": f"{y}-{m:02d}", "path": pdf(y, m, rows)})
        docs.append({"mes": f"{y}-{m:02d}", "path": ofx(y, m, rows)})
    return docs
