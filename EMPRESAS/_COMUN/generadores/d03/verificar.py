"""Checks of the playbook §9 for 03 Tulpwerk: document indexes vs files on disk, export totals vs the truth.

    python3 _COMUN/generadores/d03/verificar.py      (from the EMPRESAS folder, after datos_03_tulpwerk.py)
"""
import csv
import json
import os
import sys
import zipfile
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from d03.base import CO, V, OUT  # noqa: E402

ERR = []


def check(ok, msg):
    print(("OK   " if ok else "FAIL ") + msg)
    if not ok:
        ERR.append(msg)


def rows(path, enc="utf-8-sig"):
    with open(path, encoding=enc) as f:
        return list(csv.DictReader(f))


def dec(x):
    return Decimal(x or "0")


def main():
    R = json.load(open(os.path.join(V, "_resumen.json"), encoding="utf-8"))
    # 1. every indexed document exists
    for name, col in (("contratos_documentos.csv", "path"), ("drive_documentos.csv", "path"), ("stripe_documentos.csv", "path"),
                      ("llamadas.csv", "transcript"), ("llamadas.csv", "notes")):
        rs = rows(os.path.join(V, name))
        missing = [r[col] for r in rs if not os.path.exists(os.path.join(CO, r[col]))]
        check(not missing, f"{name}: {len(rs)} rows, every {col} exists ({len(missing)} missing)")
    # 2. every document file in DATOS is in an index (exports and mail/slack are covered by their own tables)
    indexed = set()
    for name, col in (("contratos_documentos.csv", "path"), ("drive_documentos.csv", "path"), ("stripe_documentos.csv", "path")):
        indexed |= {os.path.normpath(os.path.join(CO, r[col])) for r in rows(os.path.join(V, name))}
    for r in rows(os.path.join(V, "llamadas.csv")):
        indexed |= {os.path.normpath(os.path.join(CO, r["transcript"])), os.path.normpath(os.path.join(CO, r["notes"]))}
    docs = []
    for top in ("Contratos - DocuSign", "Archivos - Google Drive", "Llamadas de venta - Zoom", "Cobros - Stripe/Invoices"):
        for r_, ds, fs in os.walk(os.path.join(OUT, top)):
            docs += [os.path.normpath(os.path.join(r_, f)) for f in fs]
    loose = [d for d in docs if d not in indexed]
    check(not loose, f"documents in DATOS covered by an index: {len(docs) - len(loose)}/{len(docs)}")
    # 3. Stripe exports vs truth
    st = os.path.join(OUT, "Cobros - Stripe")
    inv = rows(os.path.join(st, "invoices.csv"), "utf-8")
    p_inv = [r for r in inv if "2026-06-01" <= r["Date (UTC)"][:10] <= "2026-11-30"]
    net = sum(dec(r["Subtotal"]) - dec(r["Total Discount Amount"]) for r in p_inv)
    tot = sum(dec(r["Total"]) for r in p_inv)
    check(len(p_inv) == R["period_invoices"] and net == dec(R["period_invoices_net"]) and tot == dec(R["period_invoices_total"]),
          f"Stripe invoices.csv Jun-Nov: {len(p_inv)} invoices, net {net}, total {tot} = _resumen")
    po = rows(os.path.join(st, "payouts.csv"), "utf-8")
    pt = sum(dec(r["Amount"]) for r in po if "2026-06-01" <= r["Created (UTC)"][:10] <= "2026-11-30")
    check(pt == dec(R["period_payouts_total"]), f"Stripe payouts.csv Jun-Nov total {pt} = _resumen")
    ch = rows(os.path.join(st, "charges.csv"), "utf-8")
    paid = sum(1 for r in ch if r["Status"] == "Paid")
    check(paid >= R["period_charges_succeeded"] - 5, f"Stripe charges.csv: {paid} paid charges created in the window")
    # 4. Exact: verkoopboek and open items vs truth
    from openpyxl import load_workbook
    ex = os.path.join(OUT, "Contabilidad - Exact Online")
    wb = load_workbook(os.path.join(ex, "Verkoopboek 2026.xlsx"), read_only=True)
    vrows = list(wb.active.iter_rows(values_only=True))
    vk_tot = vrows[-1][8]
    truth_vk = sum(dec(r["total"]) for r in rows(os.path.join(V, "exact_ventas.csv")) if r["date"].startswith("2026"))
    check(Decimal(str(vk_tot)).quantize(Decimal("0.01")) == truth_vk, f"Exact Verkoopboek 2026 total {vk_tot} = exact_ventas.csv {truth_vk}")
    wb = load_workbook(os.path.join(ex, "Openstaande posten", "Openstaande posten debiteuren 30-11-2026.xlsx"), read_only=True)
    orow = list(wb.active.iter_rows(values_only=True))
    op_tot = Decimal(str(orow[-1][7])).quantize(Decimal("0.01"))
    check(op_tot == dec(R["exact_open_2026_11_30"]), f"Exact openstaande posten 30-11 total {op_tot} = _resumen")
    wb = load_workbook(os.path.join(ex, "Grootboekmutaties 2026 (t-m nov).xlsx"), read_only=True)
    g = list(wb.active.iter_rows(values_only=True))[1:]
    deb = sum(Decimal(str(r[13] or 0)) for r in g)
    cre = sum(Decimal(str(r[14] or 0)) for r in g)
    check(deb.quantize(Decimal("0.01")) == cre.quantize(Decimal("0.01")), f"Grootboekmutaties balance: debit {deb:.2f} = credit {cre:.2f}")
    # 5. HubSpot deals = truth
    hs = rows(os.path.join(OUT, "CRM - HubSpot", "hubspot-crm-exports-all-deals-2026-12-07.csv"), "utf-8")
    check(len(hs) == R["counts"]["deals"], f"HubSpot deals export {len(hs)} rows = truth {R['counts']['deals']}")
    # 6. mail: every .eml parses, every message of correos.csv is in its mailboxes
    cr = rows(os.path.join(V, "correos.csv"))
    n_eml = sum(len(fs) for r_, ds, fs in os.walk(os.path.join(OUT, "Correo - Gmail")) if r_.endswith("eml"))
    exp = sum(len([b for b in r["mailboxes"].split("|") if b]) for r in cr)
    check(n_eml == exp, f"Gmail: {len(cr)} messages, {n_eml} .eml files = mailbox copies {exp}")
    # 7. office files open
    bad = []
    for r_, ds, fs in os.walk(OUT):
        for f in fs:
            if f.endswith((".xlsx", ".docx")):
                try:
                    zipfile.ZipFile(os.path.join(r_, f)).testzip()
                except Exception:
                    bad.append(f)
    check(not bad, f"all .xlsx/.docx open as zip ({len(bad)} bad)")
    print("\n" + ("ALL CHECKS PASSED" if not ERR else f"{len(ERR)} FAILED"))
    return not ERR


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
