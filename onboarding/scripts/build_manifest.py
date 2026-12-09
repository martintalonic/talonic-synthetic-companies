#!/usr/bin/env python3
"""Build onboarding/companies.json: everything needed to set up a company in Talonic.

For each company: name, location, the three onboarding personas, and every source
with where it should live so it can be connected (a mailbox, a drive, a SQL
database...), the Talonic connector, how to load it and what a full ingest costs.
For each test case (onboarding/test-cases/NN.json, if present): the sources it
needs and what ingesting them costs.

Reads:  EMPRESAS/NN */README.md, _CONTROL/organigrama_y_personas.md,
        onboarding/inventory.json (from inventory.py), onboarding/test-cases/NN.json
Writes: onboarding/companies.json
Usage:  python3 onboarding/scripts/build_manifest.py   (from the repository root)
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import mail_import  # noqa: E402
EMP = ROOT / "EMPRESAS"
OB = ROOT / "onboarding"
EUR_PER_PAGE = 0.10  # talonic_get_pricing: page_ingest, real time; batch is half

# Exports of business systems that become tables in a SQL database (one database per
# system). Their non-table files (PDF invoices, payslips...) go to the company drive.
SQL_SOURCES = {
    "01": ["Contabilidad - Colppy", "Pagos - Mercado Pago"],
    "02": ["ERP - SAP Business One", "Contabilidad - DATEV", "RRHH - Personio", "CRM - HubSpot"],
    "03": ["Contabilidad - Exact Online", "Cobros - Stripe", "CRM - HubSpot"],
    "04": ["Contabilidad - Pennylane", "Horas - Harvest", "RRHH - PayFit"],
    "05": ["TMS - KursPlan", "GPS - Lokator", "Combustible y peajes", "ERP - Comarch Optima"],
    "06": ["ERP - Sienge"],
    "07": ["ERP - TeamSystem"],
    "08": ["Contabilidad - Xero", "Gestion - Arthur Online", "Mantenimiento - Fixflo"],
    "09": ["DE / ERP - SAP", "SE / ERP - Fortnox", "UK / Contabilidad - Sage"],
    "10": ["Contabilidad - Holded", "Tienda - PrestaShop"],
}
TABLE_EXT = {"csv", "xlsx"}


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def readme_facts(cdir):
    t = (cdir / "README.md").read_text()
    name = re.match(r"# \d\d · (.+)", t).group(1).strip()
    facts = dict(re.findall(r"^\| (Industry|Location|Employees|Currency|Document languages|Period covered) \| (.+?) \|$", t, re.M))
    return name, facts


def personas(cdir):
    t = (cdir / "_CONTROL" / "organigrama_y_personas.md").read_text()
    out = []
    for m in re.finditer(r"^### Persona ([ABC]) — (.+?), (.+)$\n\n((?:- .+\n?)+)", t, re.M):
        p = {"persona": m.group(1), "name": m.group(2), "role": m.group(3)}
        for k, v in re.findall(r"^- \*\*(.+?):\*\* (.+)$", m.group(4), re.M):
            p[{"Goal": "goal", "First question (the wow moment)": "first_question", "Connects first": "connects_first",
               "Must not see": "must_not_see", "Access level": "access_level",
               "Comfort with technology": "tech_comfort"}.get(k, slug(k))] = v.strip().strip('"“”')
        out.append(p)
    return out


def mailboxes(cdir, src_path):
    d = ROOT / src_path
    return sorted(p.name for p in d.iterdir() if p.is_dir() or p.suffix.lower() == ".mbox")


def home(cid, s, stack):
    """Where the source should live so Talonic can connect it, and how to load it there."""
    label, conn, system = s["source"], s["connector"], s["system"]
    drive = "Google Drive" if stack == "google" else "SharePoint"
    folder = label.replace(" / ", " - ")
    if label in SQL_SOURCES.get(cid, []):
        others = sum(n for x, n in s["types"].items() if x not in TABLE_EXT)
        h = {"home": "SQL database", "connector": "SQL database", "load": "sql_load.py",
             "database": f"c{cid}_{slug(label)}"}
        if others:
            h["note"] = f"its {others} files that are not tables (PDF and others) go to {drive} › {folder}"
        if "HubSpot" in label:
            h["note"] = ("Best: a free HubSpot portal, importing these CSVs (Import › Companies / Contacts / Deals) "
                         "and connecting HubSpot. Fallback: the same tables in this SQL database.")
        return h
    if conn == "Gmail":
        return {"home": "Gmail mailbox", "connector": "Gmail", "load": "mail_import.py"}
    if conn == "Outlook":
        return {"home": "Outlook mailbox (Microsoft 365)", "connector": "Outlook", "load": "mail_import.py"}
    if conn.startswith("Google Drive (Meet"):
        return {"home": "Google Drive › Meet Recordings", "connector": "Google Drive", "load": "rclone",
                "note": "Meet saves transcripts as Google Docs in the organiser's Drive; upload with conversion to Docs"}
    if conn in ("Google Drive", "SharePoint", "OneDrive"):
        root = label.split(" / ")[-1].startswith("Archivos")
        return {"home": conn if root else f"{conn} › {folder}", "connector": conn, "load": "rclone"}
    if conn == "Microsoft Teams":
        return {"home": f"OneDrive › Recordings", "connector": "OneDrive", "load": "rclone",
                "note": ("Teams keeps transcripts with real meetings, which cannot be imported. Teams saves recordings "
                         "and transcripts in the organiser's OneDrive › Recordings, so they go there.")}
    if conn == "Slack":
        return {"home": "Slack workspace", "connector": "Slack", "load": "slack_export.py",
                "note": "The folder is a Slack export: zip it and import it into a new free workspace (Import data)."}
    return {"home": f"{drive} › {folder}", "connector": drive, "load": "rclone",
            "no_connector": True}


def evidence_sources(ev, srcs):
    """Which sources an evidence line points to."""
    hits = set()
    low = ev.lower()
    for s in srcs:
        label = s["source"]
        base = label.split(" / ")[-1]
        sysname = base.split(" - ", 1)[-1]
        keys = {label.lower(), base.lower(), sysname.lower()}
        keys |= {k.strip().lower() for k in re.split(r"[/,]", sysname) if len(k.strip()) > 3}
        if any(k and k in low for k in keys):
            hits.add(label)
    if hits:
        return hits
    # a path relative to a source folder, e.g. "Administración/Retenciones sufridas"
    path = re.split(r"[:(;]| — | - \(", ev)[0].strip().strip("`")
    segs = [p.strip() for p in path.split("/") if p.strip()]
    for n in (2, 1):
        if len(segs) >= n:
            for s in srcs:
                if (ROOT / s["path"] / "/".join(segs[:n])).exists():
                    hits.add(s["source"])
            if hits:
                return hits
    return hits


def trap_text(cdir, ref):
    """Text of the trap sections a reference like 'trampas_x.md V2, C1' points to."""
    m = re.match(r"(trampas_[\w]+\.md)\s*(.*)", ref)
    if not m or not (cdir / "_CONTROL" / m.group(1)).exists():
        return ""
    t = (cdir / "_CONTROL" / m.group(1)).read_text()
    out = []
    for code in re.findall(r"[A-Z]{1,3}\d+", m.group(2)):
        sec = re.search(rf"^#+ {code}\b.*?(?=^#+ |\Z)", t, re.M | re.S)
        if sec:
            out.append(sec.group(0))
    return "\n".join(out)


def main():
    inv = {c["id"]: c for c in json.loads((OB / "inventory.json").read_text())}
    out = []
    for cdir in sorted(p for p in EMP.iterdir() if re.match(r"^\d\d ", p.name)):
        cid = cdir.name[:2]
        name, facts = readme_facts(cdir)
        srcs = inv[cid]["sources"]
        stack = "google" if any(s["connector"] == "Gmail" for s in srcs) else "microsoft"
        comp = {"id": cid, "name": name, "folder": f"EMPRESAS/{cdir.name}", "stack": stack,
                "industry": facts.get("Industry"), "location": facts.get("Location"),
                "employees": facts.get("Employees"), "currency": facts.get("Currency"),
                "document_languages": facts.get("Document languages"), "period": facts.get("Period covered"),
                "personas": personas(cdir), "sources": []}
        for s in srcs:
            e = {k: s[k] for k in ("source", "path", "system", "files", "pages")}
            e["types"] = s["types"]
            e["connector_in_readme"] = s["connector"]
            e.update(home(cid, s, stack))
            if e["connector"] in ("Gmail", "Outlook"):
                e["mailboxes"] = mailboxes(cdir, s["path"])
                e["messages"] = sum(1 for _ in mail_import.messages(e))  # what mail_import.py appends
            if e["home"] == "SQL database":
                e["table_files"] = sum(n for x, n in s["types"].items() if x in TABLE_EXT)
                e["table_rows"] = s["table_rows"]
            if s["big_tables"]:
                e["big_tables"] = s["big_tables"]
            e["cost_eur"] = round(s["pages"] * EUR_PER_PAGE, 2)
            comp["sources"].append(e)
        comp["full_ingest"] = {"pages": sum(s["pages"] for s in srcs),
                               "eur": round(sum(s["pages"] for s in srcs) * EUR_PER_PAGE, 2),
                               "eur_batch": round(sum(s["pages"] for s in srcs) * EUR_PER_PAGE / 2, 2)}
        tc = OB / "test-cases" / f"{cid}.json"
        if tc.exists():
            cases = json.loads(tc.read_text())["cases"]
            pages = {s["source"]: s["pages"] for s in srcs}
            comp["cases"] = []
            for c in cases:
                need = set()
                for ev in c.get("evidence") or []:
                    need |= evidence_sources(ev, srcs)
                if not need and c.get("trap"):  # the key only names a trap: read where that trap lives
                    need = evidence_sources(trap_text(cdir, c["trap"]), srcs)
                if not need:  # last resort: the systems the question and answer mention
                    need = evidence_sources(c["question"] + " " + c["answer"], srcs)
                need = sorted(need)
                comp["cases"].append({"id": c["id"], "asked_by": c.get("asked_by"), "sources": need,
                                      "pages": sum(pages[x] for x in need),
                                      "cost_eur": round(sum(pages[x] for x in need) * EUR_PER_PAGE, 2)})
        out.append(comp)
        print(cid, name, stack, comp["full_ingest"])
    (OB / "companies.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
