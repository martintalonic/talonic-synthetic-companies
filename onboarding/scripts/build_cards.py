#!/usr/bin/env python3
"""Write one onboarding card per company: onboarding/NN-<name>.md.

A card is everything a tester needs to run the onboarding of one company: who signs
up, its sources and how to connect them with connect.py, what ingesting them costs,
and the test questions with their expected answers.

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


def conv_note(s):
    """What connect.py changes or leaves out for a source."""
    how = {"from-mbox": "{} messages come out of Google Takeout .mbox files as .eml",
           "unsigned": "{} signed .p7m files go in as their signed content (XML, PDF)",
           "as-text": "{} files (.vtt, .ofx, .n43, .se) go in as text"}
    parts = [how[k].format(f"{n:,}") for k, n in s.get("converted", {}).items() if k in how]
    sk = s.get("skipped", {})
    if sk.get("audio"):
        parts.append(f"{sk['audio']:,} voice notes (.opus) are left out: Talonic does not read audio")
    if sk.get("same message already sent"):
        parts.append(f"{sk['same message already sent']:,} copies of a message already sent are left out")
    return "; ".join(parts)


def main():
    comps = json.loads((OB / "companies.json").read_text())
    index = []
    for c in comps:
        tc = json.loads((OB / "test-cases" / f"{c['id']}.json").read_text())
        cases = {x["id"]: x for x in c.get("cases", [])}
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
        L.append(f"| Office tools (fictional) | {'Google Workspace' if c['stack'] == 'google' else 'Microsoft 365'} |\n")
        L.append("Create a new Talonic workspace with the company name, signed up as one of these people. They are "
                 "fictional, so use an email you control, such as a `+` alias of your own (`you+"
                 f"{slug(c['folder'].split('/')[-1][3:].split()[0])}@yourcompany.com`). Their org chart: "
                 f"[`organigrama_y_personas.md`]({link(c['folder'] + '/_CONTROL/organigrama_y_personas.md')}).\n")
        L.append("| | Person | Access | Connects first | First question (the wow moment) | Must not see |\n|---|---|---|---|---|---|")
        for p in c["personas"]:
            L.append(f"| {p['persona']} | **{p['name']}**, {p['role']} | {p.get('access_level', '')} | {p.get('connects_first', '')} "
                     f"| “{p.get('first_question', '')}” | {p.get('must_not_see', '')} |")
        L.append("")

        L.append("## 2. Connect the sources\n")
        L.append("Nothing real stands behind these systems, so [`connect.py`](scripts/connect.py) stands in for the "
                 "connectors: each folder of the export becomes a Talonic source with the same name, and its files "
                 "are uploaded into it. The *real customer* column says which connector the company would use "
                 "if it existed.\n")
        L.append("| Source (folder of the export) | System | Real customer | Documents | Pages ≈ | Full ingest ≈ |\n"
                 "|---|---|---|---:|---:|---:|")
        tot = 0
        for s in c["sources"]:
            L.append(f"| [{s['source']}]({link(s['path'])}) | {s['system']} | {s['connector']} | "
                     f"{s['documents']:,} | {s['pages']:,} | {eur(s['cost_eur'])} |")
            tot += s["pages"]
        L.append(f"| **All** | | | **{sum(s['documents'] for s in c['sources']):,}** | **{tot:,}** | "
                 f"**{eur(tot * 0.1)}** |\n")
        notes = []
        for s in c["sources"]:
            parts = []
            if s.get("mailboxes"):
                parts.append(f"{s['messages']:,} messages from {len(s['mailboxes'])} mailboxes "
                             f"({', '.join(s['mailboxes'])})")
            if conv_note(s):
                parts.append(conv_note(s))
            if parts:
                notes.append(f"- **{s['source']}**: {'; '.join(parts)}.")
            for b in s.get("big_tables", []):
                notes.append(f"- **Big table**: `{b['file']}` in {s['source']} has {b['rows']:,} rows "
                             f"(≈ {b['pages']:,} pages, {eur(b['pages'] * 0.1)}).")
        if notes:
            L.append("Notes:\n")
            L += notes
            L.append("")
        L.append("From the repository root. For now these only show the plan and the cost: nothing is uploaded "
                 "until the team agrees, and then `--upload` sends it (see the [guide](README.md)).\n")
        L.append("```bash")
        L.append(f"python3 onboarding/scripts/connect.py --company {c['id']} --list")
        L.append(f"python3 onboarding/scripts/connect.py --company {c['id']} --cheapest")
        L.append("```\n")

        L.append("## 3. Start small\n")
        L.append(f"Ingesting everything costs about **{eur(tot * 0.1)}** at real-time rates ({eur(tot * 0.05)} in batch), "
                 "by the estimate in the guide. Start with the cheapest questions (`--cheapest`). Permission questions are "
                 "left out here and in `--first`: they only count when asked logged in as that person (see the guide).\n")
        byid = {x["id"]: x for x in tc["cases"]}

        def rows(ids):
            out = ["| Question | Needs | Pages ≈ | Cost ≈ |", "|---|---|---:|---:|"]
            for q in ids:
                x, k = byid[q], cases.get(q, {})
                who = (x.get("asked_by") or "Sample question").split(",")[0]
                out.append(f"| [{q}](#{q.lower()}) · {who} | {', '.join(k.get('sources', [])) or '—'} | "
                           f"{k.get('pages', 0):,} | {eur(k.get('cost_eur', 0))} |")
            return out
        L += rows(c.get("cheapest_cases", []))
        L.append("\nThen the questions each persona asks first, their wow moment (`--first`):\n")
        L += rows(c.get("first_cases", []))
        L.append("\nCheaper still: `--batch` halves the price (results within 48 hours), `--since 2026-11-01` sends "
                 "mail from that day on only, and `--question Q07` connects just what one question needs.\n")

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
    T = ["| | Company | Sources | Documents | Pages ≈ | Full ingest ≈ | Cheapest 3 ≈ | First questions ≈ | Questions |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c, n, p, k in index:
        cases = {x["id"]: x for x in c.get("cases", [])}
        first = sorted({s for q in c.get("first_cases", []) for s in cases[q]["sources"]})
        fp = sum(s["pages"] for s in c["sources"] if s["source"] in first)
        cheap = {s for q in c.get("cheapest_cases", []) for s in cases[q]["sources"]}
        cp = sum(s["pages"] for s in c["sources"] if s["source"] in cheap)
        T.append(f"| {c['id']} | [{c['name']}]({n}) | {len(c['sources'])} | "
                 f"{sum(s['documents'] for s in c['sources']):,} | {p:,} | {eur(p * 0.1)} | {eur(cp * 0.1)} | "
                 f"{eur(fp * 0.1)} | {k} |")
    tp = sum(p for _, _, p, _ in index)
    T.append(f"| | **Total** | {sum(len(c['sources']) for c, *_ in index)} | "
             f"{sum(s['documents'] for c, *_ in index for s in c['sources']):,} | **{tp:,}** | "
             f"**{eur(tp * 0.1)}** | | | {sum(k for *_, k in index)} |")
    readme = OB / "README.md"
    t = readme.read_text()
    t = re.sub(r"<!-- companies:start -->.*<!-- companies:end -->",
               "<!-- companies:start -->\n" + "\n".join(T) + "\n<!-- companies:end -->", t, flags=re.S)
    readme.write_text(t)


if __name__ == "__main__":
    main()
