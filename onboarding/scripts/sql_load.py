#!/usr/bin/env python3
"""Load the business-system exports of the companies into PostgreSQL.

Every source marked "SQL database" in onboarding/companies.json (ERP, TMS, GPS,
accounting, HR, CRM, shop...) becomes one database, e.g. c05_tms_kursplan, and each
CSV/XLSX export becomes a typed table in it (monthly files of the same export are
merged, with a _source_file column). Each company gets a read-only login, cNN_reader,
that sees only its own databases: that is what a tester types into Talonic's
"SQL database" connector.

Needs: python3 with openpyxl, and psql on the PATH.

  python3 onboarding/scripts/sql_load.py --url 'postgresql://postgres:PASS@HOST:PORT/postgres' \\
          [--companies 05 02] [--single-db NAME] [--credentials FILE]
  python3 onboarding/scripts/sql_load.py --dry-run OUT_DIR      # only write the .sql files

--url          an admin login on the server (it creates databases and roles).
--single-db    put every source in one database, one schema per source (for hosts
               that give you a single database, such as Supabase).
--credentials  where the reader passwords are written (default:
               ~/talonic-sql-credentials.json). Never commit that file.
Run it again at any time: it drops and rebuilds what it created.
"""
import argparse
import csv
import datetime as dt
import io
import json
import re
import secrets
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
csv.field_size_limit(sys.maxsize)

STOP = {"na", "a", "al", "to", "bis", "du", "au", "de", "del", "from", "per", "t", "m", "tm", "e", "y", "and", "und"}
DATE_RX = [r"\d{4}-\d{2}-\d{2}", r"\d{4}-\d{2}", r"\d{2}[./-]\d{2}[./-]\d{4}", r"\d{2}-\d{2}\.\d{4}",
           r"\b(?:19|20)\d{4}\b", r"\b(?:19|20)\d{2}\b",
           r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b"]


# ---------------------------------------------------------------- names

def ascii_slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def table_base(fname, sheet=None):
    stem = re.sub(r"\.(csv|xlsx)$", "", fname, flags=re.I)
    if sheet:
        stem += " " + sheet
    low = stem.lower()
    for rx in DATE_RX:
        low = re.sub(rx, " ", low)
    toks = [t for t in ascii_slug(low).split("_") if t]
    while toks and toks[-1] in STOP:
        toks.pop()
    while toks and toks[0] in STOP:
        toks.pop(0)
    return ("_".join(toks) or "export")[:55]


def ident(name):
    """Quoted identifier, truncated to Postgres' 63-byte limit."""
    b = name.encode("utf-8")[:63]
    while True:
        try:
            name = b.decode("utf-8")
            break
        except UnicodeDecodeError:
            b = b[:-1]
    return '"' + name.replace('"', '""') + '"'


# ---------------------------------------------------------------- reading

ZERO_DATE = re.compile(r"^0000-00-00( 00:00:00)?$")  # MySQL's "no date" (PrestaShop): NULL here


def empty(v):
    return v is None or (isinstance(v, str) and (not v.strip() or bool(ZERO_DATE.match(v.strip()))))


def find_header(rows):
    widths = [sum(1 for v in r if not empty(v)) for r in rows[:80]]
    mx = max(widths or [0])
    if mx < 2:
        return None
    for i, r in enumerate(rows[:25]):
        vals = [v for v in r if not empty(v)]
        if len(vals) >= max(2, 0.6 * mx) and all(isinstance(v, str) for v in vals) and len(set(vals)) == len(vals):
            return i
    return None


def read_csv(path):
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    sample = "\n".join(txt.splitlines()[:30])
    delim = max([";", ",", "\t", "|"], key=sample.count)
    rows = list(csv.reader(io.StringIO(txt), delimiter=delim))
    return [("", rows)], delim


def read_xlsx(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    out = []
    for ws in wb.worksheets:
        out.append((ws.title, [list(r) for r in ws.iter_rows(values_only=True)]))
    return out, None


# ---------------------------------------------------------------- typing

RX = {
    "int": re.compile(r"^-?\d+$"),
    "dot": re.compile(r"^-?\d+\.\d+$"),
    "us": re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$"),
    "eu": re.compile(r"^-?(\d{1,3}([. ]\d{3})+|\d+)(,\d+)?$"),
    "iso": re.compile(r"^\d{4}-\d{2}-\d{2}$"),
    "isots": re.compile(r"^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2}(\.\d+)?)?$"),
    "dmy": re.compile(r"^(\d{2})[./](\d{2})[./](\d{4})$"),
}


def str_type(vals, delim):
    """Type of a CSV column from its non-empty string values -> (sqltype, converter)."""
    v = [x.strip() for x in vals]
    if not v:
        return "text", None
    if all(RX["int"].match(x) for x in v):
        if any(len(x.lstrip("-")) > 1 and x.lstrip("-").startswith("0") for x in v) or max(len(x) for x in v) >= 10:
            return "text", None
        return "bigint", lambda x: x
    if all(RX["int"].match(x) or RX["dot"].match(x) for x in v) and not any(x.lstrip("-").startswith("0") and len(x.split(".")[0].lstrip("-")) > 1 for x in v):
        return "numeric", lambda x: x
    if delim != ";" and all(RX["int"].match(x) or RX["dot"].match(x) or RX["us"].match(x) for x in v):
        return "numeric", lambda x: x.replace(",", "")
    if delim in (";", "\t") and all(RX["eu"].match(x) for x in v) and any("," in x for x in v):
        return "numeric", lambda x: x.replace(".", "").replace(" ", "").replace(",", ".")
    if all(RX["iso"].match(x) for x in v):
        return "date", lambda x: x
    if all(RX["isots"].match(x) for x in v):
        return "timestamp", lambda x: x.replace("T", " ")
    if all(RX["dmy"].match(x) for x in v):
        dmy = [RX["dmy"].match(x).groups() for x in v]
        if all(1 <= int(d) <= 31 and 1 <= int(m) <= 12 for d, m, _ in dmy):
            return "date", lambda x: "{2}-{1}-{0}".format(*RX["dmy"].match(x.strip()).groups())
        if all(1 <= int(m) <= 31 and 1 <= int(d) <= 12 for m, d, _ in dmy):
            return "date", lambda x: "{2}-{0}-{1}".format(*RX["dmy"].match(x.strip()).groups())
    return "text", None


def py_type(vals):
    """Type of an XLSX column from its native values."""
    if not vals:
        return "text", None
    if all(isinstance(x, bool) for x in vals):
        return "boolean", lambda x: "true" if x else "false"
    if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in vals):
        if all(isinstance(x, int) or float(x).is_integer() for x in vals):
            return "bigint", lambda x: str(int(x))
        return "numeric", lambda x: repr(float(x)) if isinstance(x, float) else str(x)
    if all(isinstance(x, (dt.datetime, dt.date)) for x in vals):
        if all(not isinstance(x, dt.datetime) or x.time() == dt.time(0) for x in vals):
            return "date", lambda x: x.strftime("%Y-%m-%d")
        return "timestamp", lambda x: x.isoformat(sep=" ")
    if all(isinstance(x, str) for x in vals):
        return str_type(vals, None)
    return "text", None


def to_text(x):
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    if isinstance(x, dt.datetime):
        return x.isoformat(sep=" ") if x.time() != dt.time(0) else x.strftime("%Y-%m-%d")
    if isinstance(x, dt.date):
        return x.strftime("%Y-%m-%d")
    return str(x)


# ---------------------------------------------------------------- tables

def sheet_table(rows, delim):
    """-> (columns, data rows) or None when the sheet is not a table."""
    h = find_header(rows)
    if h is None:
        return None
    header = rows[h]
    data = [r for r in rows[h + 1:] if any(not empty(v) for v in r)]
    width = max([len(header)] + [max((i + 1 for i, v in enumerate(r) if not empty(v)), default=0) for r in data])
    while width > 0 and empty(header[width - 1] if width - 1 < len(header) else None) and \
            all(empty(r[width - 1]) if width - 1 < len(r) else True for r in data):
        width -= 1
    cols, seen = [], {}
    for j in range(width):
        c = header[j] if j < len(header) and not empty(header[j]) else f"col{j + 1}"
        c = str(c).strip()
        seen[c] = seen.get(c, 0) + 1
        cols.append(c if seen[c] == 1 else f"{c}_{seen[c]}")
    data = [[(r[j] if j < len(r) else None) for j in range(width)] for r in data]
    return cols, data


def build_tables(src):
    """All tables of one source: {name: {"cols", "rows", "files"}} and the files that are not tables."""
    folder = ROOT / src["path"]
    groups, skipped = {}, []
    for f in sorted(folder.rglob("*")):
        if not f.is_file() or f.suffix.lower() not in (".csv", ".xlsx"):
            continue
        rel = str(f.relative_to(folder))
        try:
            sheets, delim = read_csv(f) if f.suffix.lower() == ".csv" else read_xlsx(f)
        except Exception as e:  # unreadable: leave it to the drive
            skipped.append(f"{rel} ({e.__class__.__name__})")
            continue
        for sheet, rows in sheets:
            t = sheet_table(rows, delim)
            if not t:
                skipped.append(rel + (f" › {sheet}" if sheet and len(sheets) > 1 else ""))
                continue
            cols, data = t
            base = table_base(f.name, sheet if len(sheets) > 1 else None)
            key = (base, tuple(cols))
            g = groups.setdefault(key, {"cols": cols, "rows": [], "files": [], "delim": delim})
            g["rows"] += [(rel, r) for r in data]
            g["files"].append(rel + (f" › {sheet}" if sheet and len(sheets) > 1 else ""))
    tables, used = {}, {}
    for (base, _), g in sorted(groups.items(), key=lambda kv: kv[0][0]):
        used[base] = used.get(base, 0) + 1
        name = base if used[base] == 1 else f"{base}_{used[base]}"
        tables[name] = g
    return tables, skipped


def table_sql(name, g, schema=None):
    cols, rows, merged = g["cols"], g["rows"], len(g["files"]) > 1
    types, convs = [], []
    for j in range(len(cols)):
        vals = [r[j] for _, r in rows if not empty(r[j])]
        if vals and all(isinstance(v, str) for v in vals):
            t, c = str_type(vals, g["delim"])
        else:
            t, c = py_type(vals)
        types.append(t)
        convs.append(c)
    q = (ident(schema) + "." if schema else "") + ident(name)
    names = [ident(c) for c in cols] + (['"_source_file"'] if merged else [])
    defs = [f"  {n} {t}" for n, t in zip(names, types + (["text"] if merged else []))]
    out = [f"DROP TABLE IF EXISTS {q};", f"CREATE TABLE {q} (\n" + ",\n".join(defs) + "\n);",
           f"COMMENT ON TABLE {q} IS " + "'" + ("Export: " + "; ".join(g["files"])).replace("'", "''") + "';",
           f"COPY {q} ({', '.join(names)}) FROM STDIN WITH (FORMAT csv, NULL '');"]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for rel, r in rows:
        line = []
        for v, t, c in zip(r, types, convs):
            if empty(v):
                line.append(None)
            elif c:
                line.append(c(v if not isinstance(v, str) else v.strip()))
            else:
                line.append(to_text(v))
        w.writerow(line + ([rel] if merged else []))
    data = buf.getvalue()
    data = "\n".join(("\\." if l == "\\." else l) for l in data.split("\n"))
    out.append(data + "\\.\n")
    return "\n".join(out), len(rows), types


# ---------------------------------------------------------------- server

def with_db(url, db):
    p = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, "/" + db, p.query, p.fragment))


def psql(url, sql, label):
    with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False, encoding="utf-8") as fh:
        fh.write(sql)
        name = fh.name
    r = subprocess.run(["psql", url, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", name],
                       capture_output=True, text=True)
    Path(name).unlink()
    if r.returncode:
        sys.exit(f"psql failed on {label}:\n{r.stderr[-3000:]}")


def lit(s):
    return "'" + s.replace("'", "''") + "'"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", help="admin connection URL")
    ap.add_argument("--companies", nargs="*", help="ids, e.g. 05 02 (default: all)")
    ap.add_argument("--single-db", help="one database with a schema per source")
    ap.add_argument("--credentials", default=str(Path.home() / "talonic-sql-credentials.json"))
    ap.add_argument("--dry-run", metavar="OUT_DIR", help="write the .sql files instead of loading")
    a = ap.parse_args()
    if not a.url and not a.dry_run:
        ap.error("give --url or --dry-run")

    comps = json.loads((ROOT / "onboarding" / "companies.json").read_text())
    comps = [c for c in comps if not a.companies or c["id"] in a.companies]
    creds_path = Path(a.credentials).expanduser()
    creds = json.loads(creds_path.read_text()) if creds_path.exists() else {}
    host = urllib.parse.urlsplit(a.url) if a.url else None
    report = []

    if a.single_db and a.url:
        psql(a.url, f"SELECT 1;", "connect")
        exists = subprocess.run(["psql", a.url, "-X", "-tAc", f"SELECT 1 FROM pg_database WHERE datname={lit(a.single_db)}"],
                                capture_output=True, text=True).stdout.strip()
        if not exists:
            psql(a.url, f'CREATE DATABASE {ident(a.single_db)};', "create db")

    for c in comps:
        role = f"c{c['id']}_reader"
        pw = creds.get(role, {}).get("password") or secrets.token_urlsafe(18)
        if a.url:
            psql(a.url, f"""DO $$BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname={lit(role)}) THEN
    EXECUTE format('ALTER ROLE %I LOGIN PASSWORD %L', {lit(role)}, {lit(pw)});
  ELSE
    EXECUTE format('CREATE ROLE %I LOGIN PASSWORD %L', {lit(role)}, {lit(pw)});
  END IF;
END$$;""", role)
        dbs = []
        for s in c["sources"]:
            if s.get("home") != "SQL database":
                continue
            db = s["database"]
            tables, skipped = build_tables(s)
            schema = db if a.single_db else None
            parts = []
            if a.single_db:
                parts += [f"DROP SCHEMA IF EXISTS {ident(db)} CASCADE;", f"CREATE SCHEMA {ident(db)};",
                          f"COMMENT ON SCHEMA {ident(db)} IS {lit(c['name'] + ' · ' + s['system'])};"]
            else:
                parts += ["SET client_min_messages = warning;"]
            nrows = 0
            for name, g in tables.items():
                sql, n, _ = table_sql(name, g, schema)
                parts.append(sql)
                nrows += n
            sch = ident(db) if a.single_db else "public"
            parts += [f"GRANT USAGE ON SCHEMA {sch} TO {ident(role)};",
                      f"GRANT SELECT ON ALL TABLES IN SCHEMA {sch} TO {ident(role)};"]
            body = "\n".join(parts) + "\n"
            if a.dry_run:
                out = Path(a.dry_run)
                out.mkdir(parents=True, exist_ok=True)
                (out / f"{db}.sql").write_text(body, encoding="utf-8")
            else:
                if a.single_db:
                    psql(with_db(a.url, a.single_db), body, db)
                    psql(with_db(a.url, a.single_db), f"GRANT CONNECT ON DATABASE {ident(a.single_db)} TO {ident(role)};", db)
                else:
                    psql(a.url, f"DROP DATABASE IF EXISTS {ident(db)} WITH (FORCE);", db)
                    psql(a.url, f"CREATE DATABASE {ident(db)};\n"
                                f"COMMENT ON DATABASE {ident(db)} IS {lit(c['name'] + ' · ' + s['system'])};\n"
                                f"REVOKE ALL ON DATABASE {ident(db)} FROM PUBLIC;\n"
                                f"GRANT CONNECT ON DATABASE {ident(db)} TO {ident(role)};", db)
                    psql(with_db(a.url, db), "REVOKE CREATE ON SCHEMA public FROM PUBLIC;\n" + body, db)
            dbs.append({"database": a.single_db or db, "schema": schema or "public", "source": s["source"],
                        "tables": len(tables), "rows": nrows})
            report.append((c["id"], s["source"], db, len(tables), nrows, skipped))
            print(f"{c['id']} {s['source']:32s} -> {db:34s} {len(tables):3d} tables {nrows:7d} rows"
                  + (f"  (not tables: {len(skipped)})" if skipped else ""), flush=True)
        if a.url:
            creds[role] = {"company": c["name"], "user": role, "password": pw, "host": host.hostname,
                           "port": host.port or 5432, "databases": dbs}
            creds_path.write_text(json.dumps(creds, ensure_ascii=False, indent=1) + "\n")
            creds_path.chmod(0o600)
    if a.url:
        print(f"\nReader logins written to {creds_path} (keep it private).")
    skipped = [(cid, src, x) for cid, src, _, _, _, sk in report for x in sk]
    if skipped:
        print("\nFiles kept as documents (no table found in them):")
        for cid, src, x in skipped:
            print(f"  {cid} {src}: {x}")


if __name__ == "__main__":
    main()
