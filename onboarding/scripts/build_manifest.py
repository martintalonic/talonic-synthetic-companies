#!/usr/bin/env python3
"""Build onboarding/companies.json: everything needed to set up a company in Talonic.

For each company: name, location, the three onboarding personas, every source (the
system it stands for, the connector a real customer would use, what connect.py sends
and what that costs), the first questions to ask
and the cheapest ones. For each test case
(onboarding/test-cases/NN.json, if present): the sources it needs and what
ingesting them costs.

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
EMP = ROOT / "EMPRESAS"
OB = ROOT / "onboarding"
EUR_PER_PAGE = 0.10  # talonic_get_pricing: page_ingest, real time; batch is half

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


def mailboxes(src_path):
    return sorted(p.name for p in (ROOT / src_path).iterdir() if p.is_dir())


def is_permission(case):
    """A permission question only counts when asked logged in as that person, so it is no place to start."""
    return bool(re.search("permission", case.get("type") or "", re.I))


def first_cases(cases):
    """Q01 and the first question of each persona, leaving out permission questions:
    section 3 of the card, connect.py --first."""
    out, seen = [], set()
    for x in cases:
        if is_permission(x):
            continue
        m = re.match(r"Persona ([ABC])", x.get("asked_by") or "")
        if x["id"] == "Q01" or (m and m.group(1) not in seen):
            if m:
                seen.add(m.group(1))
            out.append(x["id"])
    return out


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
            e = {k: s[k] for k in ("source", "path", "system", "connector", "files", "documents", "pages",
                                   "messages", "converted", "skipped", "types")}
            if e["connector"] in ("Gmail", "Outlook"):
                e["mailboxes"] = mailboxes(s["path"])
            if s["table_rows"]:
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
            comp["first_cases"] = first_cases(cases)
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
                comp["cases"].append({"id": c["id"], "asked_by": c.get("asked_by"),
                                      "permissions": is_permission(c), "sources": need,
                                      "pages": sum(pages[x] for x in need),
                                      "cost_eur": round(sum(pages[x] for x in need) * EUR_PER_PAGE, 2)})
            # the three cheapest questions to try (connect.py --cheapest), permission questions left out
            comp["cheapest_cases"] = [x["id"] for x in sorted((x for x in comp["cases"]
                                                               if x["sources"] and not x["permissions"]),
                                                              key=lambda x: (x["cost_eur"], x["id"]))[:3]]
        out.append(comp)
        print(cid, name, stack, comp["full_ingest"])
    (OB / "companies.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
