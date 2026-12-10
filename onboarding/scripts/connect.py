#!/usr/bin/env python3
"""Connect a synthetic company's sources to Talonic: no real accounts needed.

Every company is fictional, and so are its systems: there is no real Gmail, SAP or
SharePoint behind them. This script stands in for the connectors. Each export folder
of the company (DATOS/<source>, e.g. "Correo - Outlook" or "TMS - KursPlan") becomes
a source of the same name in the Talonic workspace, and its files are uploaded into
it with Talonic's API, the way the real connector would bring them in.

By default it only shows the plan and what it would cost: nothing is sent to Talonic
without --upload. For now nothing is uploaded: the team agreed not to put the data
into Talonic yet.

  python3 onboarding/scripts/connect.py --company 05 --list
  python3 onboarding/scripts/connect.py --company 05 --cheapest
  python3 onboarding/scripts/connect.py --company 05 --first
  python3 onboarding/scripts/connect.py --company 05 --source "TMS - KursPlan" --source "Correo - Outlook"
  python3 onboarding/scripts/connect.py --company 05 --question Q07 --batch
  python3 onboarding/scripts/connect.py --company 05 --cheapest --upload      (only once agreed)
  python3 onboarding/scripts/connect.py --sample                              (one file of each kind)

What to connect (one of them):
  --list            the company's sources: files, pages, cost, and the questions that need each
  --first           the sources the first questions need (section 3 of the company's card)
  --cheapest        the sources the three cheapest questions need (also in section 3)
                    (both leave out permission questions: they need that person's login)
  --question QNN    the sources that question needs (repeatable)
  --source LABEL    one source by its folder name (repeatable)
  --all             every source
  --sample          instead of a company: one or two files of each kind, from all ten companies
                    (onboarding/sample.json), into one source "Format sample" of a test workspace,
                    to see how Talonic reads each kind. It mixes companies: never a company's workspace.

Options:
  --upload          really create the sources and upload the files (needs the key)
  --batch           Talonic's batch mode: half price, processed within 48 hours
  --since DATE      mail only: messages from that day on (YYYY-MM-DD), for a cheaper first ingest
  --yes             go ahead when the estimate is above EUR 50 (otherwise the script stops)
  --workers N       uploads in parallel (default 4)
  --check           after an upload: what Talonic made of each document (status, pages it counted
                    against the estimate, type, language, fields). Reads only; needs the key

The key (only for --upload): create an API key in the company's Talonic workspace (the app's API key
settings, or talonic_create_api_key) and put it in the environment, never in a file of this
repository:  export TALONIC_API_KEY=tlnc_...   (TALONIC_API_URL to use another server)

What changes on the way, because Talonic does not read the original format:
  .mbox (Google Takeout)   each message becomes an .eml; one already exported as .eml is skipped
  .p7m (signed files)      the signed content (the FatturaPA XML, the PDF) is uploaded
  .vtt .ofx .n43 .se       uploaded as text: ".txt" is added to the name
  .opus (voice notes)      skipped: Talonic does not read audio
Every document carries metadata: company, source, system, the connector it stands for
and its path in the export. A second run skips what was already uploaded (state in
onboarding/out/, which git ignores). Needs only Python 3, plus the packages of
requirements.txt for the page estimate, and openssl for the .p7m files.
"""
import argparse
import concurrent.futures
import datetime as dt
import email
import email.utils
import hashlib
import json
import mailbox
import os
import re
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.request
import uuid
from email import policy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import inventory  # noqa: E402  (the page rules)

OUT = ROOT / "onboarding" / "out"
EUR_PER_PAGE = 0.10
ASK_ABOVE_EUR = 50
# Talonic sits behind Cloudflare, which refuses Python's default client name (error 1010)
USER_AGENT = "talonic-synthetic-connect/1.0"
AS_TEXT = {"vtt", "ofx", "n43", "se"}
AUDIO = {"opus", "ogg", "mp3", "m4a", "wav"}
SAMPLE_SOURCE = "Format sample"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def eur(x):
    return f"€{x:,.0f}" if x >= 10 else f"€{x:,.2f}"


# ---------------------------------------------------------------- what a source sends

def unsign(data):
    """The content of a CAdES/PKCS#7 signed file (.p7m), or None."""
    try:
        r = subprocess.run(["openssl", "smime", "-verify", "-noverify", "-inform", "DER", "-binary"],
                           input=data, capture_output=True, timeout=60)
        return r.stdout if r.returncode == 0 and r.stdout else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def msg_date(msg):
    try:
        d = email.utils.parsedate_to_datetime(msg.get("Date"))
        return d.date() if d else None
    except Exception:
        return None


def safe_name(s, n=80):
    s = re.sub(r'[\\/:*?"<>|\r\n\t]+', " ", s or "").strip()
    return re.sub(r"\s+", " ", s)[:n].strip() or "message"


def items(folder, since=None, only=None):
    """Every document a source sends to Talonic, in a stable order.

    Yields dicts: rel (path in the export, unique), name (file name sent), data (bytes),
    pages (estimate), how (as-is | from-mbox | unsigned | as-text), date (mail);
    or rel and skip (the reason) for what is not sent. With only (a set of rel), just those.
    """
    folder = Path(folder)
    files = sorted(f for f in folder.rglob("*") if f.is_file() and not f.name.startswith("."))
    seen = set()  # Message-IDs: a message exported twice (.eml and .mbox, or two mailboxes) goes once

    def mail(rel, name, raw, how):
        msg = email.message_from_bytes(raw, policy=policy.default)
        mid = (msg.get("Message-ID") or "").strip()
        if mid and mid in seen:
            return {"rel": rel, "skip": "same message already sent"}
        seen.add(mid)
        d = msg_date(msg)
        if since and d and d < since:
            return {"rel": rel, "skip": "before --since"}
        return {"rel": rel, "name": name, "data": raw, "pages": inventory.msg_pages(msg)["pages"],
                "how": how, "date": d.isoformat() if d else None}

    for f in files:  # first everything but the mbox files, so their copies are known
        rel = str(f.relative_to(folder))
        low = f.name.lower()
        ext = low.rsplit(".", 1)[-1] if "." in low else ""
        if ext == "mbox" or (only is not None and rel not in only):
            continue
        if ext in AUDIO:
            yield {"rel": rel, "skip": "audio"}
            continue
        data = f.read_bytes()
        if ext == "eml":
            yield mail(rel, f.name, data, "as-is")
        elif ext == "p7m":
            inner = unsign(data)
            if inner is None:
                yield {"rel": rel, "skip": "could not open the signature (is openssl installed?)"}
                continue
            name = f.name[:-4]
            yield {"rel": rel, "name": name, "data": inner, "pages": inventory.file_stats(name, inner)["pages"],
                   "how": "unsigned"}
        elif ext in AS_TEXT:
            yield {"rel": rel, "name": f.name + ".txt", "data": data,
                   "pages": inventory.file_stats(f.name, data)["pages"], "how": "as-text"}
        else:
            st = inventory.file_stats(f.name, data)
            yield {"rel": rel, "name": f.name, "data": data, "pages": st["pages"], "rows": st.get("rows"),
                   "how": "as-is"}
    for f in files:
        if not f.name.lower().endswith(".mbox"):
            continue
        base = str(f.parent.relative_to(folder))
        if only is not None and not any(f"#{f.name}:" in o and (base == "." or o.startswith(base + "/")) for o in only):
            continue
        names = set()
        for i, m in enumerate(mailbox.mbox(str(f))):
            raw = m.as_bytes()
            msg = email.message_from_bytes(raw, policy=policy.default)
            label = str(msg.get("X-Gmail-Labels") or "").split(",")[0].strip()
            d = msg_date(msg)
            name = safe_name(f"{d.isoformat() if d else 'undated'} {msg.get('Subject') or ''}") + ".eml"
            while name in names:
                name = name[:-4] + "_.eml"
            names.add(name)
            rel = "/".join(p for p in (base if base != "." else "", label, name) if p) + f"#{f.name}:{i}"
            if only is None or rel in only:
                yield mail(rel, name, raw, "from-mbox")


# ---------------------------------------------------------------- the company and its questions

def company(cid):
    comps = json.loads((ROOT / "onboarding" / "companies.json").read_text())
    c = next((c for c in comps if c["id"] == cid), None)
    if not c:
        sys.exit(f"Unknown company {cid}: use 01 to 10.")
    return c


def pick(c, a):
    labels = {s["source"]: s for s in c["sources"]}
    cases = {x["id"]: x for x in c.get("cases", [])}
    want = []
    if a.all:
        want = list(labels)
    if a.first:
        for q in c.get("first_cases", []):
            want += cases[q]["sources"]
    if a.cheapest:
        for q in c.get("cheapest_cases", []):
            want += cases[q]["sources"]
    for q in a.question or []:
        q = q.upper() if q.upper().startswith("Q") else f"Q{int(q):02d}"
        if q not in cases:
            sys.exit(f"{c['id']} has no question {q} (Q01 to Q{len(cases):02d}).")
        if not cases[q]["sources"]:
            print(f"{q}: the answer key names no source for it; connect the one it is about with --source.")
        want += cases[q]["sources"]
    for s in a.source or []:
        hit = [l for l in labels if l.lower() == s.lower()] or [l for l in labels if s.lower() in l.lower()]
        if len(hit) != 1:
            sys.exit(f"Source {s!r}: " + ("no match" if not hit else f"matches {hit}") +
                     ". Sources of this company: " + "; ".join(labels))
        want += hit
    out = []
    for l in want:
        if l not in out:
            out.append(l)
    return [labels[l] for l in out]


def show_list(c):
    print(f"{c['id']} · {c['name']}: {len(c['sources'])} sources\n")
    need = {}
    for x in c.get("cases", []):
        for s in x["sources"]:
            need.setdefault(s, []).append(x["id"])
    print(f"{'Source':45} {'stands for':32} {'docs':>6} {'pages':>7} {'cost':>7}  questions")
    for s in c["sources"]:
        q = need.get(s["source"], [])
        print(f"{s['source']:45} {s['connector']:32} {s.get('documents', s['files']):6,} {s['pages']:7,} "
              f"{eur(s['cost_eur']):>7}  {', '.join(q[:8]) + (' …' if len(q) > 8 else '')}")
    print(f"\nFirst questions: {', '.join(c.get('first_cases', []))}  (--first)")
    print(f"Cheapest questions: {', '.join(c.get('cheapest_cases', []))}  (--cheapest)")


def sample_files():
    """The files of onboarding/sample.json, each read the way its source sends it."""
    spec = json.loads((ROOT / "onboarding" / "sample.json").read_text())["files"]
    comps = {c["id"]: c for c in json.loads((ROOT / "onboarding" / "companies.json").read_text())}
    out = []
    for e in spec:
        c = comps[e["company"]]
        s = next((s for s in c["sources"] if s["source"] == e["source"]), None)
        if not s:
            sys.exit(f"sample.json: {e['company']} has no source {e['source']!r}.")
        x = next(items(ROOT / s["path"], only={e["file"]}), None)
        if x is None or "skip" in x:
            sys.exit(f"sample.json: {e['company']} · {e['source']}: {e['file']} "
                     + ("is not there." if x is None else f"is not sent ({x['skip']})."))
        x.update(rel=f"{c['id']}/{e['source']}/{e['file']}", path=e["file"].split("#")[0], entry=e,
                 meta={"company": f"{c['id']} {c['name']}", "source": e["source"], "system": s["system"],
                       "stands_for": s["connector"], "kind": e["kind"], "language": e["lang"]})
        out.append(x)
    return out


# ---------------------------------------------------------------- Talonic API

class Talonic:
    def __init__(self, url, key):
        self.url, self.key = url.rstrip("/"), key

    def call(self, method, path, body=None, ctype=None, idem=None, tries=6):
        for i in range(tries):
            req = urllib.request.Request(self.url + path, data=body, method=method)
            req.add_header("Authorization", f"Bearer {self.key}")
            req.add_header("User-Agent", USER_AGENT)
            req.add_header("Accept", "application/json")
            if ctype:
                req.add_header("Content-Type", ctype)
            if idem:
                req.add_header("Idempotency-Key", idem)
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    t = r.read()
                    return json.loads(t) if t else {}
            except urllib.error.HTTPError as e:
                t = e.read().decode("utf-8", "replace")
                if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                    time.sleep(float(e.headers.get("Retry-After") or 2 ** i))
                    continue
                raise RuntimeError(f"{method} {path}: HTTP {e.code} {t[:300]}")
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                if i < tries - 1:
                    time.sleep(2 ** i)
                    continue
                raise RuntimeError(f"{method} {path}: {e}")

    def source_id(self, name):
        for s in self.call("GET", "/v1/sources").get("data", []):
            if s.get("name") == name:
                return s["id"]
        return self.call("POST", "/v1/sources", json.dumps({"name": name}).encode(), "application/json")["id"]

    def documents(self, sid):
        out, cur = [], None
        while True:
            r = self.call("GET", f"/v1/sources/{sid}/documents?limit=100" + (f"&cursor={cur}" if cur else ""))
            out += r.get("data", [])
            cur = (r.get("pagination") or {}).get("next_cursor")
            if not cur:
                return out

    def upload(self, sid, name, data, fields, idem):
        b = uuid.uuid4().hex
        parts = []
        for k, v in fields.items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        fn = name.replace('"', "'")
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{fn}"\r\n'
                     f"Content-Type: application/octet-stream\r\n\r\n".encode() + data + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        return self.call("POST", f"/v1/sources/{sid}/documents", b"".join(parts),
                         f"multipart/form-data; boundary={b}", idem)


# ---------------------------------------------------------------- after the upload

def check(api, state, plan):
    """What Talonic made of each uploaded document. Reads only."""
    tot = {"docs": 0, "est": 0, "talonic": 0}
    states = {}
    for s, _, _, sent in plan:
        label = s["source"]
        sid = state["sources"].get(label)
        if not sid:
            print(f"\n{label}: not uploaded to this workspace yet.")
            continue
        ids = state["done"].get(label, {})
        by_id = {v: k for k, v in ids.items()}
        est = {x["rel"]: x for x in sent}
        docs = api.documents(sid)
        print(f"\n{label}: {len(docs)} documents in Talonic, {len(ids)} uploaded from here")
        print(f"  {'status':10} {'est':>4} {'Tal.':>4} {'lang':5} {'text':7} {'fields':>6}  {'type detected':34} file")
        for d in sorted(docs, key=lambda d: d.get("filename") or ""):
            full = api.call("GET", f"/v1/documents/{d['id']}") if len(docs) <= 300 else d
            x = est.get(by_id.get(d["id"], ""), {})
            p_est, p_tal = x.get("pages"), full.get("pages")
            states[full.get("status")] = states.get(full.get("status"), 0) + 1
            tot["docs"] += 1
            if p_est is not None and p_tal is not None:
                tot["est"] += p_est
                tot["talonic"] += p_tal
            text = (full.get("text_source") or "")[:7] + ("!" if full.get("text_degraded") else "")
            print(f"  {str(full.get('status')):10} {'' if p_est is None else p_est:>4} {'' if p_tal is None else p_tal:>4} "
                  f"{(full.get('language_detected') or '')[:5]:5} {text:7} {str(full.get('field_count') or ''):>6}  "
                  f"{(full.get('type_detected') or '')[:34]:34} {(full.get('filename') or '')[:50]}")
            if full.get("error"):
                print(f"  {'':10} ↳ {str(full['error'])[:150]}")
    if tot["docs"]:
        print(f"\n{tot['docs']} documents: " + ", ".join(f"{n} {k}" for k, n in states.items())
              + f". Pages: {tot['est']} estimated here, {tot['talonic']} counted by Talonic"
              + " (est = this script's estimate, Tal. = Talonic's count; text ! = Talonic flags the text as degraded).")


# ---------------------------------------------------------------- main

def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--company", help="01 to 10")
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--first", action="store_true")
    ap.add_argument("--cheapest", action="store_true")
    ap.add_argument("--question", action="append")
    ap.add_argument("--source", action="append")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help=argparse.SUPPRESS)  # the default: kept for old commands
    ap.add_argument("--batch", action="store_true")
    ap.add_argument("--since", type=dt.date.fromisoformat)
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.sample:
        c = None
        state_file = OUT / "connect-sample.json"
    else:
        if not a.company:
            ap.error("say which company (--company 01 to 10), or --sample")
        c = company(f"{int(a.company):02d}")
        if a.list or not (a.first or a.cheapest or a.question or a.source or a.all):
            show_list(c)
            return
        srcs = pick(c, a)
        if not srcs:
            sys.exit("Nothing to connect.")
        state_file = OUT / f"connect-{c['id']}.json"

    dry = not a.upload
    key = os.environ.get("TALONIC_API_KEY", "")
    if (a.upload or a.check) and not key:
        sys.exit("Set TALONIC_API_KEY first: an API key of the Talonic workspace (onboarding/README.md, step 1).")
    url = os.environ.get("TALONIC_API_URL", "https://api.talonic.com")
    ws = hashlib.sha256(f"{url} {key}".encode()).hexdigest()[:16]
    state = json.loads(state_file.read_text()) if state_file.exists() else {}
    if key and state.get("workspace") != ws:
        state = {"workspace": ws, "sources": {}, "done": {}}
    state.setdefault("sources", {})
    state.setdefault("done", {})

    # plan: what each source sends, what is left, what it costs
    plan, pages, left_pages = [], 0, 0
    if a.sample:
        xs = sample_files()
        done = state["done"].get(SAMPLE_SOURCE, {}) if key else {}
        todo = [x for x in xs if x["rel"] not in done]
        pages, left_pages = sum(x["pages"] for x in xs), sum(x["pages"] for x in todo)
        print(f"Format sample: {len(xs)} files of the ten companies, into one source {SAMPLE_SOURCE!r}"
              + (" — plan only, nothing is uploaded" if dry and not a.check else ""))
        print(f"\n  {'kind':14} {'co':3} {'language':8} {'pages':>5}  {'sent as':10} file")
        for x in xs:
            e = x["entry"]
            print(f"  {e['kind']:14} {e['company']:3} {e['lang']:8} {x['pages']:5}  {x['how']:10} {x['name'][:58]}"
                  + ("  (already there)" if x["rel"] in done else ""))
            print(f"  {'':14} {'':3} {'':8} {'':5}  {'':10} ↳ {e['why']}")
        plan.append(({"source": SAMPLE_SOURCE}, "sample", todo, xs))
    else:
        print(f"{c['id']} · {c['name']}" + (" — plan only, nothing is uploaded" if dry and not a.check else ""))
        for s in srcs:
            its = list(items(ROOT / s["path"], a.since))
            send = [x for x in its if "skip" not in x]
            base = {"company": f"{c['id']} {c['name']}", "source": s["source"], "system": s["system"],
                    "stands_for": s["connector"]}
            for x in send:
                x.update(meta=base, path=x["rel"].split("#")[0])
            done = state["done"].get(s["source"], {})
            todo = [x for x in send if x["rel"] not in done]
            p, lp = sum(x["pages"] for x in send), sum(x["pages"] for x in todo)
            pages, left_pages = pages + p, left_pages + lp
            how, skip = {}, {}
            for x in its:
                if "skip" in x:
                    skip[x["skip"]] = skip.get(x["skip"], 0) + 1
                elif x["how"] != "as-is":
                    how[x["how"]] = how.get(x["how"], 0) + 1
            extra = ", ".join([f"{n} {k}" for k, n in how.items()] + [f"{n} skipped ({k})" for k, n in skip.items()])
            print(f"  {s['source']:42} {len(send):6,} docs {p:7,} pages"
                  + (f", {len(send) - len(todo):,} already there" if len(todo) < len(send) else "")
                  + (f"  [{extra}]" if extra else ""))
            plan.append((s, f"{c['id']}-{slug(s['source'])}", todo, send))
    if a.check:
        check(Talonic(url, key), state, plan)
        return
    rate = EUR_PER_PAGE / (2 if a.batch else 1)
    cost = left_pages * rate
    print(f"  {'To upload':42} {sum(len(t) for _, _, t, _ in plan):6,} docs {left_pages:7,} pages  ≈ {eur(cost)}"
          f" ({'batch' if a.batch else 'real time'}; estimate, €0.10 a page in real time, half in batch)")
    if dry:
        print("\nNothing was uploaded. Add --upload to send it, once the team has agreed to put data into Talonic.")
        return
    if cost > ASK_ABOVE_EUR and not a.yes:
        sys.exit(f"That is above €{ASK_ABOVE_EUR}. Run again with --yes to go ahead, or pick fewer sources, "
                 "--since for mail, or --batch.")

    api = Talonic(url, key)
    OUT.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()

    def save():
        tmp = state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False))
        tmp.replace(state_file)

    errors = []
    for s, batch, todo, _ in plan:
        label = s["source"]
        try:
            sid = state["sources"].get(label) or api.source_id(label)
        except RuntimeError as e:
            if re.search(r"cloudflare|error 1010", str(e), re.I):
                hint = " Cloudflare blocked the request before it reached Talonic."
            elif re.search(r"HTTP 40[13]", str(e)):
                hint = " Check TALONIC_API_KEY: it must be a key of this workspace, allowed to upload."
            else:
                hint = ""
            sys.exit(f"Talonic refused to create the source {label!r}: {e}.{hint}")
        state["sources"][label] = sid
        state["done"].setdefault(label, {})
        save()
        if not todo:
            print(f"{label}: already uploaded")
            continue

        def send(x):
            meta = dict(x["meta"], path=x["path"])
            if x.get("date"):
                meta["date"] = x["date"]
            fields = {"processing_mode": "batch" if a.batch else "realtime",
                      "batch_id": batch, "metadata": json.dumps(meta)}  # \u escapes: safe whatever the charset
            idem = hashlib.sha256(f"{sid} {x['rel']}".encode()).hexdigest()
            return x, api.upload(sid, x["name"], x["data"], fields, idem)

        n = dup = 0
        with concurrent.futures.ThreadPoolExecutor(max(1, a.workers)) as pool:
            futs = [pool.submit(send, x) for x in todo]
            for f in concurrent.futures.as_completed(futs):
                try:
                    x, r = f.result()
                except Exception as e:  # noqa: BLE001
                    errors.append(str(e))
                    continue
                with lock:
                    state["done"][label][x["rel"]] = r.get("document_id")
                    n += 1
                    dup += r.get("status") == "duplicate"
                    if n % 50 == 0:
                        save()
                        print(f"  {label}: {n:,}/{len(todo):,}", flush=True)
        save()
        print(f"{label}: {n:,} uploaded" + (f" ({dup:,} Talonic already had)" if dup else ""))
    if errors:
        print(f"\n{len(errors)} uploads failed; run the same command again to retry them. First errors:")
        for e in errors[:5]:
            print("  " + e)
        sys.exit(1)
    print("\nDone. Talonic now reads the documents: follow it in the app (Sources) or with talonic_ingest_queue_status.")


if __name__ == "__main__":
    main()
