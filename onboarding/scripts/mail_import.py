#!/usr/bin/env python3
"""Put a company's exported emails into a real mailbox (Gmail or Microsoft 365) over IMAP.

Each original mailbox of the export (spedycja@..., finance@..., "Erik Johansson"...)
becomes a folder (a label, in Gmail) of the test mailbox, keeping its sub-folders.
Messages keep their original date, sender, recipients and attachments, so once the
mailbox is connected in Talonic (Gmail / Outlook connector) it looks lived in.

  python3 onboarding/scripts/mail_import.py --company 05 --dry-run
  python3 onboarding/scripts/mail_import.py --company 05 --host outlook.office365.com \\
          --user test.wislotrans@yourtenant.onmicrosoft.com --oauth-token "$TOKEN"
  python3 onboarding/scripts/mail_import.py --company 01 --host imap.gmail.com \\
          --user test.brotesur@gmail.com --password 'app password' --since 2026-09-01

Login:
  Gmail          IMAP on, and an app password (Google account › Security › 2-Step
                 Verification › App passwords). Or --oauth-token with a token for
                 https://mail.google.com/.
  Microsoft 365  basic passwords are off for IMAP. Register an app in Entra ID (Microsoft
                 Entra admin center › App registrations: public client flows on, delegated
                 permission IMAP.AccessAsUser.All) and pass --ms-client-id: the script shows
                 a code to sign in with as the test user. Or pass --oauth-token yourself.

Options:
  --mailbox NAME   only that original mailbox (repeatable)
  --since DATE     only messages from that day on (cheaper ingest: see costs in the README)
  --flat           everything into INBOX instead of one folder per original mailbox
  --state FILE     remembers what was appended, so a second run resumes (default in ~)
Needs only Python 3.
"""
import argparse
import email
import urllib.error
import urllib.parse
import urllib.request
import email.utils
import imaplib
import json
import mailbox
import re
import sys
import time
from email import policy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def mutf7(s):
    """IMAP modified UTF-7 for folder names (RFC 3501 5.1.3)."""
    out, buf = [], []

    def flush():
        if buf:
            b = "".join(buf).encode("utf-16-be")
            import base64
            out.append("&" + base64.b64encode(b).decode().rstrip("=").replace("/", ",") + "-")
            buf.clear()
    for ch in s:
        if 0x20 <= ord(ch) <= 0x7e:
            flush()
            out.append("&-" if ch == "&" else ch)
        else:
            buf.append(ch)
    flush()
    return "".join(out)


def quote(name):
    return '"' + name.replace("\\", "\\\\").replace('"', '\\"') + '"'


def mail_sources(cid):
    comps = json.loads((ROOT / "onboarding" / "companies.json").read_text())
    c = next((c for c in comps if c["id"] == cid), None)
    if not c:
        sys.exit(f"unknown company {cid}")
    return c, [s for s in c["sources"] if s.get("load") == "mail_import.py"]


def messages(src):
    """Yield (mailbox, subfolder, raw bytes, date, key) for every message, once per mailbox."""
    base = ROOT / src["path"]
    unit = src["source"].split(" / ")[0] + " - " if " / " in src["source"] else ""
    for mb in sorted(p for p in base.iterdir() if p.is_dir()):
        name = unit + mb.name
        seen = set()  # the same message can sit in two mailboxes: each keeps its copy
        mboxes = sorted(mb.rglob("*.mbox"))
        items = []
        if mboxes:  # Google Takeout: one mbox per mailbox, labels in X-Gmail-Labels
            for f in mboxes:
                for m in mailbox.mbox(str(f)):
                    raw = m.as_bytes()
                    labels = str(m.get("X-Gmail-Labels") or "").split(",")
                    items.append((labels[0].strip() if labels and labels[0].strip() else "", raw))
        for f in sorted(mb.rglob("*.eml")):
            rel = f.parent.relative_to(mb)
            sub = "" if str(rel) in (".", "eml") else str(rel)
            items.append((sub, f.read_bytes()))
        for sub, raw in items:
            msg = email.message_from_bytes(raw, policy=policy.default)
            mid = (msg.get("Message-ID") or "").strip() or str(hash(raw))
            if mid in seen:
                continue
            seen.add(mid)
            try:
                date = email.utils.parsedate_to_datetime(msg.get("Date"))
            except Exception:
                date = None
            yield name, sub, raw, date, name + " " + mid


def ms_device_token(client_id, tenant):
    """Microsoft sign-in with a device code: prints a code to enter at microsoft.com/devicelogin."""
    base = f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0"
    post = lambda url, data: json.load(urllib.request.urlopen(url, urllib.parse.urlencode(data).encode()))
    r = post(base + "/devicecode", {"client_id": client_id,
                                    "scope": "https://outlook.office.com/IMAP.AccessAsUser.All offline_access"})
    print(r["message"], flush=True)
    while True:
        time.sleep(r.get("interval", 5))
        try:
            return post(base + "/token", {"grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                                          "client_id": client_id, "device_code": r["device_code"]})["access_token"]
        except urllib.error.HTTPError as e:
            err = json.load(e).get("error")
            if err not in ("authorization_pending", "slow_down"):
                sys.exit(f"Microsoft sign-in failed: {err}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--company", required=True)
    ap.add_argument("--host")
    ap.add_argument("--port", type=int, default=993)
    ap.add_argument("--user")
    ap.add_argument("--password")
    ap.add_argument("--oauth-token")
    ap.add_argument("--ms-client-id", help="Entra app id: sign in to Microsoft 365 with a device code")
    ap.add_argument("--ms-tenant", default="organizations")
    ap.add_argument("--mailbox", action="append")
    ap.add_argument("--since")
    ap.add_argument("--flat", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--state")
    a = ap.parse_args()
    comp, srcs = mail_sources(a.company)
    since = time.strptime(a.since, "%Y-%m-%d") if a.since else None

    plan = []
    for s in srcs:
        for name, sub, raw, date, mid in messages(s):
            if a.mailbox and name not in a.mailbox and name.split(" - ", 1)[-1] not in a.mailbox:
                continue
            if since and date and date.timetuple()[:3] < since[:3]:
                continue
            folder = "INBOX" if a.flat else "/".join(x for x in (name, sub) if x)
            plan.append((folder, raw, date, mid))

    by = {}
    for folder, raw, date, _ in plan:
        f = by.setdefault(folder, [0, None, None])
        f[0] += 1
        if date:
            d = date.date().isoformat()
            f[1] = min(f[1] or d, d)
            f[2] = max(f[2] or d, d)
    print(f"{comp['id']} {comp['name']}: {len(plan)} messages")
    for folder, (n, d1, d2) in sorted(by.items()):
        print(f"  {folder:60s} {n:5d}  {d1} → {d2}")
    if a.dry_run:
        return
    if a.ms_client_id and not a.oauth_token:
        a.oauth_token = ms_device_token(a.ms_client_id, a.ms_tenant)
        a.host = a.host or "outlook.office365.com"
    if not (a.host and a.user and (a.password or a.oauth_token)):
        sys.exit("give --host, --user and --password, --oauth-token or --ms-client-id (or --dry-run)")

    state_path = Path(a.state or Path.home() / f".talonic-mail-import-{a.company}-{a.user}.json")
    done = set(json.loads(state_path.read_text())) if state_path.exists() else set()
    imap = imaplib.IMAP4_SSL(a.host, a.port)
    if a.oauth_token:
        imap.authenticate("XOAUTH2", lambda _: f"user={a.user}\x01auth=Bearer {a.oauth_token}\x01\x01".encode())
    else:
        imap.login(a.user, a.password)
    typ, data = imap.list()
    m = re.match(rb'\(.*?\) "(.)"', data[0] or b'() "/" ""')
    delim = m.group(1).decode() if m else "/"

    created = set()
    n = 0
    for folder, raw, date, mid in plan:
        if mid in done:
            continue
        target = "INBOX" if folder == "INBOX" else mutf7(folder.replace("/", delim))
        if target not in created and target != "INBOX":
            parts = target.split(delim)
            for i in range(1, len(parts) + 1):
                imap.create(quote(delim.join(parts[:i])))  # "already exists" is fine
            created.add(target)
        when = imaplib.Time2Internaldate(date) if date else None
        typ, resp = imap.append(quote(target), r"(\Seen)", when, raw)
        if typ != "OK":
            sys.exit(f"append failed for {folder}: {resp}")
        done.add(mid)
        n += 1
        if n % 50 == 0:
            state_path.write_text(json.dumps(sorted(done)))
            print(f"  {n} appended…", flush=True)
    state_path.write_text(json.dumps(sorted(done)))
    imap.logout()
    print(f"appended {n} messages (state in {state_path})")


if __name__ == "__main__":
    main()
