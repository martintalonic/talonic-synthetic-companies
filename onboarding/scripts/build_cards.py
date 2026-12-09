#!/usr/bin/env python3
"""Write one onboarding card per company: onboarding/NN-<name>.md.

A card is everything a tester needs to run the onboarding of one company: who signs
up, where each source lives and how to connect it, what ingesting it costs, and the
test questions with their expected answers.

Reads onboarding/companies.json and onboarding/test-cases/NN.json.
Usage: python3 onboarding/scripts/build_cards.py   (from the repository root)
"""
import json
import re
import unicodedata
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OB = ROOT / "onboarding"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def link(path):
    return "../" + urllib.parse.quote(path)


def eur(x):
    return f"€{x:,.0f}" if x >= 10 else f"€{x:,.2f}"


def card_name(c):
    """'EMPRESAS/05 Wislotrans Logistyka - Polonia' -> '05-wislotrans-logistyka.md'."""
    return slug(c["folder"].split("/")[-1].rsplit(" - ", 1)[0]) + ".md"


def load_how(s):
    return {"sql_load.py": "`sql_load.py`", "mail_import.py": "`mail_import.py`", "rclone": "`upload_files.py` (rclone)",
            "slack_export.py": "`slack_export.py`, then Slack › Import"}.get(s["load"], s["load"])


def main():
    comps = json.loads((OB / "companies.json").read_text())
    index = []
    for c in comps:
        tc = json.loads((OB / "test-cases" / f"{c['id']}.json").read_text())
        cases = {x["id"]: x for x in c.get("cases", [])}
        src_pages = {s["source"]: s["pages"] for s in c["sources"]}
        L = []
        L.append(f"# {c['id']} · {c['name']} — onboarding test\n")
        L.append(f"> Fictional company built to test Talonic. Profile and sources: [company README]({link(c['folder'] + '/README.md')}). "
                 f"Test questions as JSON: [`test-cases/{c['id']}.json`](test-cases/{c['id']}.json).\n")
        L.append("## 1. Sign up as the company\n")
        L.append("| | |\n|---|---|")
        L.append(f"| Company name in Talonic | **{c['name']}** |")
        L.append(f"| Industry · location | {c['industry']} · {c['location']} |")
        L.append(f"| Employees · currency | {c['employees']} · {c['currency']} |")
        L.append(f"| Documents written in | {c['document_languages']} |")
        L.append(f"| Data period · \"today\" | {c['period']} · {tc.get('today') or 'end of the period'} |")
        L.append(f"| Office tools | {'Google Workspace' if c['stack'] == 'google' else 'Microsoft 365'} |\n")
        L.append("Sign up as one of these people (their org chart: "
                 f"[`organigrama_y_personas.md`]({link(c['folder'] + '/_CONTROL/organigrama_y_personas.md')})):\n")
        L.append("| | Person | Access | Connects first | First question (the wow moment) | Must not see |\n|---|---|---|---|---|---|")
        for p in c["personas"]:
            L.append(f"| {p['persona']} | **{p['name']}**, {p['role']} | {p.get('access_level', '')} | {p.get('connects_first', '')} "
                     f"| “{p.get('first_question', '')}” | {p.get('must_not_see', '')} |")
        L.append("")

        L.append("## 2. Connect the sources\n")
        L.append("Each folder of the export needs a real home before Talonic can connect it. "
                 "Section 3 of the [onboarding guide](README.md) explains the accounts and the scripts.\n")
        L.append("| Source in the export | Lives in | Talonic connector | Load with | Files | Pages ≈ | Full ingest ≈ |\n|---|---|---|---|---:|---:|---:|")
        tot = 0
        for s in c["sources"]:
            home = s["home"] + (f" `{s['database']}`" if s.get("database") else "")
            L.append(f"| [{s['source']}]({link(s['path'])}) | {home} | {s['connector']} | {load_how(s)} | "
                     f"{s['files']:,} | {s['pages']:,} | {eur(s['cost_eur'])} |")
            tot += s["pages"]
        L.append(f"| **All** | | | | | **{tot:,}** | **{eur(tot * 0.1)}** |\n")
        notes = []
        drive = "Google Drive" if c["stack"] == "google" else "SharePoint"
        nocon = [s["source"] for s in c["sources"] if s.get("no_connector")]
        if nocon:
            notes.append(f"- **No Talonic connector** for {', '.join(nocon)}: their files go to folders of the company "
                         f"{drive}, the way small companies keep exports, and come in through the {drive} connector.")
        for s in c["sources"]:
            if s.get("note"):
                notes.append(f"- **{s['source']}**: {s['note'].rstrip('.')}.")
            if s.get("mailboxes"):
                notes.append(f"- **{s['source']}**: {s['messages']:,} messages from {len(s['mailboxes'])} mailboxes "
                             f"({', '.join(s['mailboxes'])}); each becomes a folder of the test mailbox.")
            for b in s.get("big_tables", []):
                notes.append(f"- **Big table**: `{b['file']}` in {s['source']} has {b['rows']:,} rows "
                             f"(≈ {b['pages']:,} pages, {eur(b['pages'] * 0.1)}, if read as a document).")
        if notes:
            L.append("Notes:\n")
            L += notes
            L.append("")
        sql = [s for s in c["sources"] if s.get("home") == "SQL database"]
        if sql:
            L.append(f"SQL login for this company: user `c{c['id']}_reader` (read-only, sees only these databases: "
                     + ", ".join(f"`{s['database']}`" for s in sql) + "). Password: from whoever ran `sql_load.py`.\n")

        L.append("## 3. Start small\n")
        L.append(f"Ingesting everything costs about **{eur(tot * 0.1)}** at real-time rates ({eur(tot * 0.05)} in batch), "
                 "by the estimate in the guide. Connect only what the first questions need:\n")
        L.append("| Question | Needs | Pages ≈ | Cost ≈ |\n|---|---|---:|---:|")
        firsts, seen_p = [], set()
        for x in tc["cases"]:
            who = (x.get("asked_by") or "")
            m = re.match(r"Persona ([ABC])", who)
            if x["id"] == "Q01" or (m and m.group(1) not in seen_p):
                if m:
                    seen_p.add(m.group(1))
                firsts.append(x)
        for x in firsts:
            k = cases.get(x["id"], {})
            who = (x.get("asked_by") or "Sample question").split(",")[0]
            L.append(f"| [{x['id']}](#{x['id'].lower()}) · {who} | {', '.join(k.get('sources', [])) or '—'} | "
                     f"{k.get('pages', 0):,} | {eur(k.get('cost_eur', 0))} |")
        L.append("\nCheaper still: load mail from one month only (`mail_import.py --since`), copy only the sources a "
                 "question needs (`upload_files.py --only`), and leave big tables out of the first ingest.\n")

        L.append("## 4. Ask the agent\n")
        if tc.get("notes"):
            L.append(f"> {tc['notes']}\n")
        L.append("Ask in English or in the company's language. A pass needs the same figures, documents and names "
                 "as the expected answer.\n")
        for x in tc["cases"]:
            k = cases.get(x["id"], {})
            meta = " · ".join(v for v in [x.get("type"), x.get("difficulty"), x.get("asked_by")] if v)
            L.append(f"### {x['id']}\n")
            L.append(f"*{meta}*\n")
            L.append(f"**Question.** {x['question']}\n")
            ans = x["answer"].replace("\n", "  \n")
            L.append(f"**Expected answer.** {ans}\n")
            if x.get("evidence"):
                L.append("**Where it is.** " + "; ".join(f"`{e}`" if "/" in e and ":" not in e else e
                                                          for e in x["evidence"]) + "\n")
            if k.get("sources"):
                L.append(f"**Sources to connect.** {', '.join(k['sources'])} (≈ {k['pages']:,} pages, {eur(k['cost_eur'])})\n")
            if x.get("trap"):
                L.append(f"**Trap.** `{x['trap']}`\n")
        name = card_name(c)
        (OB / name).write_text("\n".join(L).rstrip() + "\n")
        index.append((c, name, tot, len(tc["cases"])))
        print(name, len(tc["cases"]), "cases")
    # the companies table of onboarding/README.md
    T = ["| | Company | Office tools | Sources | Mailboxes | SQL databases | Pages ≈ | Full ingest ≈ | Questions |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for c, n, p, k in index:
        T.append(f"| {c['id']} | [{c['name']}]({n}) | {'Google' if c['stack'] == 'google' else 'Microsoft 365'} | "
                 f"{len(c['sources'])} | {sum(len(s.get('mailboxes', [])) for s in c['sources'])} | "
                 f"{sum(1 for s in c['sources'] if s.get('home') == 'SQL database')} | {p:,} | {eur(p * 0.1)} | {k} |")
    tp = sum(p for _, _, p, _ in index)
    T.append(f"| | **Total** | | {sum(len(c['sources']) for c, *_ in index)} | | "
             f"{sum(1 for c, *_ in index for s in c['sources'] if s.get('home') == 'SQL database')} | **{tp:,}** | "
             f"**{eur(tp * 0.1)}** | {sum(k for *_, k in index)} |")
    readme = OB / "README.md"
    t = readme.read_text()
    t = re.sub(r"<!-- companies:start -->.*<!-- companies:end -->",
               "<!-- companies:start -->\n" + "\n".join(T) + "\n<!-- companies:end -->", t, flags=re.S)
    readme.write_text(t)


if __name__ == "__main__":
    main()
