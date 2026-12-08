"""Final checks for company 02 (PLAYBOOK §9). Run from EMPRESAS after a full run:
    python3 _COMUN/generadores/kv02/verificar.py              # checks
    python3 _COMUN/generadores/kv02/verificar.py --md5 FILE   # also write an md5 manifest (compare two runs with diff)
"""
import csv
import glob
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kv02.base import CO, DATOS, VERDAD, F, V, dec  # noqa: E402

DOC_SYSTEMS = [F[k] for k in ("outlook", "vertraege", "zert", "qm", "einkauf", "vertrieb", "ein", "aus", "teams")]
EXPORT_SYSTEMS = [F[k] for k in ("sap", "datev", "hubspot", "personio")]
errors = []


def err(msg):
    errors.append(msg)
    print("ERROR", msg)


def all_files():
    out = []
    for dp, dn, fn in os.walk(DATOS):
        for f in fn:
            out.append(os.path.join(dp, f))
    return sorted(out)


def rel(p):
    return "DATOS/" + os.path.relpath(p, DATOS).replace(os.sep, "/")


def check_registries(files):
    reg = set()
    n = 0
    for path in sorted(glob.glob(os.path.join(VERDAD, "*_documentos.csv"))):
        with open(path, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        cols = [c for c in (rows[0].keys() if rows else []) if c == "ruta" or c in ("notizen", "transkript")]
        for r in rows:
            for c in cols:
                for p in (r[c] or "").split("|"):
                    if not p:
                        continue
                    n += 1
                    if not os.path.exists(os.path.join(CO, p)):
                        err(f"{os.path.basename(path)}: missing file {p}")
                    reg.add(p)
        print(f"{os.path.basename(path)}: {len(rows)} rows")
    print(f"registry paths: {n}")
    unreg = [rel(p) for p in files if any(rel(p).startswith("DATOS/" + s + "/") for s in DOC_SYSTEMS) and rel(p) not in reg]
    if unreg:
        err(f"{len(unreg)} document files not in any *_documentos.csv, e.g. {unreg[:5]}")
    return reg


def read_sap(name):
    with open(os.path.join(DATOS, F["sap"], name + ".csv"), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def n(s):
    return Decimal(s.replace(",", ".")) if s else Decimal(0)


def check_totals():
    res = json.load(open(os.path.join(VERDAD, "_resumen.json"), encoding="utf-8"))
    # revenue 2025 from SAP OINV/ORIN (net = DocTotal - VatSum)
    rev = Decimal(0)
    for t, sign in (("OINV", 1), ("ORIN", -1)):
        for r in read_sap(t):
            if r["DocDate"][:4] == "2025":
                rev += sign * (n(r["DocTotal"]) - n(r["VatSum"]))
    want = Decimal(res["revenue_2025_net_eur"])
    print(f"SAP revenue 2025: {rev} (truth {want})")
    if rev != want:
        err(f"SAP revenue 2025 {rev} != {want}")
    # open items at the end: SAP OINV DocTotal - PaidToDate, credit notes not yet settled
    op = Decimal(0)
    for r in read_sap("OINV"):
        if r["DocStatus"] == "O":
            op += n(r["DocTotal"]) - n(r["PaidToDate"])
    print(f"SAP open invoices: {op} (truth open items {res['customer_open_items_at_end_gross']})")
    # DATEV OPOS November 2026
    try:
        import openpyxl
        wb = openpyxl.load_workbook(glob.glob(os.path.join(DATOS, F["datev"], "OPOS", "OPOS-Liste 2026-11*.xlsx"))[0], read_only=True)
        tot = [r for r in wb["Debitoren"].iter_rows(values_only=True) if r and r[0] == "Summe Debitoren"][0][8]
        print(f"DATEV OPOS Debitoren 30.11.2026: {tot}")
        if Decimal(str(tot)).quantize(Decimal("0.01")) != Decimal(res["customer_open_items_at_end_gross"]):
            err("DATEV OPOS != truth open items")
    except Exception as e:  # noqa: BLE001
        err(f"DATEV OPOS check failed: {e}")
    # DATEV revenue 2025 from the Buchungsstapel (debtor postings against revenue accounts, VAT split as DATEV does)
    from kv02 import datev
    rows = datev.build_bookings()
    mv = defaultdict(Decimal)
    for r in rows:
        if r["d"].year != 2025:
            continue
        for s_, h_, u in datev.tax_split(r):
            mv[s_] += u
            mv[h_] -= u
    drev = -sum(mv[k] for k in ("4400", "4120", "4125", "4720", "4724", "4727", "4769", "4766"))
    print(f"DATEV revenue 2025: {drev}")
    if drev != want:
        err(f"DATEV revenue 2025 {drev} != {want}")
    # count of lines in the EXTF files equals the bookings
    lines = 0
    for p in glob.glob(os.path.join(DATOS, F["datev"], "Buchungsstapel", "*.csv")):
        with open(p, encoding="cp1252") as f:
            lines += sum(1 for _ in f) - 2
    print(f"DATEV booking lines in files: {lines} (built {len(rows)})")
    if lines != len(rows):
        err("DATEV EXTF lines != bookings")
    # supplier invoices: SAP OPCH count = posted invoices in the truth
    posted = [f for f in V.facturas_compra if f["gebucht_am"] and not f["typ"].startswith("Gutschrift")]
    if len(read_sap("OPCH")) != len(posted):
        err("OPCH count != posted supplier invoices")
    # outgoing ZUGFeRD count
    zf = len([f for f in V.facturas_venta if f["format"].startswith("ZUGFeRD")])
    files = [p for p in glob.glob(os.path.join(DATOS, F["aus"], "**", "*.pdf"), recursive=True)]
    print(f"Ausgangsrechnungen PDFs: {len(files)} (truth ZUGFeRD {zf})")
    if len(files) < zf:
        err("fewer outgoing ZUGFeRD files than in the truth")


def md5_manifest(files, path):
    with open(path, "w") as f:
        for p in files:
            f.write(f"{hashlib.md5(open(p, 'rb').read()).hexdigest()}  {rel(p)}\n")
    print("md5 manifest:", path, len(files))


def main():
    files = all_files()
    c = Counter(rel(p).split("/")[1] for p in files)
    print("files per system:", dict(sorted(c.items())), "total", len(files))
    check_registries(files)
    check_totals()
    if "--md5" in sys.argv:
        md5_manifest(files, sys.argv[sys.argv.index("--md5") + 1])
    print("OK" if not errors else f"{len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
