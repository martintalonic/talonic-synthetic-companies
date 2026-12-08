"""Build ejemplos.js and ejemplos/<id>/: a dozen real documents per company, with previews, for the dashboard.

For each company it groups the DATOS files by document type (the file entries of the dashboard tree), picks
about 12 types spread over systems and formats, takes the middle file of each type and makes a preview:
first page as JPEG for PDF, spreadsheets and Word files (LibreOffice), resized photos, the voice note itself,
and parsed text for mail, XML, CSV, Slack exports and other plain-text formats.

    python3 _build_ejemplos.py      -> writes ejemplos.js and ejemplos/ next to this script (both gitignored)
Needs pdftoppm, LibreOffice (soffice) and Pillow.
"""
import csv
import email
import html
import io
import json
import mailbox
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.dom.minidom
from collections import defaultdict
from email import policy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _build_archivos as B  # noqa: E402
from PIL import Image  # noqa: E402

OUT = os.path.join(HERE, "ejemplos")
PER_COMPANY = 12
SKIP_EXT = {"p7m", "opus"}  # signed containers; voice notes are not published
WIDTH = 1000
TEXT_MAX = 2600
# Personal addresses at free mail providers could belong to real people: masked in text previews, and documents
# rendered as images (where they cannot be masked) are skipped when they contain one.
FREEMAIL = re.compile(r"([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*@((?:gmail|googlemail|hotmail|outlook|live|yahoo|icloud|me|gmx|web|"
                      r"wp|o2|onet|interia|libero|virgilio|uol|bol|terra|orange|free|wanadoo|laposte|t-online|aol|proton|"
                      r"protonmail)\.[a-z.]{2,8})", re.I)


def mask(s):
    return FREEMAIL.sub(lambda m: m.group(1) + "•••@" + m.group(2), s) if isinstance(s, str) else s


def doc_text(path, ext):
    """Text of a document that will be shown as an image, to look for personal addresses."""
    try:
        if ext == "pdf":
            return subprocess.run(["pdftotext", "-q", path, "-"], capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
        if ext in ("xlsx", "docx"):
            import zipfile
            with zipfile.ZipFile(path) as z:
                return " ".join(z.read(n).decode("utf-8", "replace") for n in z.namelist() if n.endswith(".xml"))
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""
    return ""


def groups_for(cid, tree):
    """{type name: sorted DATOS files} using the same matching as the dashboard tree."""
    base = os.path.join(B.ROOT, B.FOLDERS[cid])
    claimed = {}
    for n in tree:
        B.resolve(n, [base], None, claimed)
    datos = os.path.join(base, "DATOS") + os.sep
    g = defaultdict(list)
    for fp, name in claimed.items():
        if fp.startswith(datos):
            g[name if isinstance(name, str) else " · ".join(name)].append(fp)
    return {k: sorted(v) for k, v in g.items()}, datos


def system_of(rel):
    parts = rel.split("/")
    return "/".join(parts[:2]) if re.match(r"^(SE|DE|ES|UK) - ", parts[0]) and len(parts) > 2 else parts[0]


def pick(groups, datos):
    cands = []
    for name, ps in groups.items():
        fp = ps[len(ps) // 2]
        rel = os.path.relpath(fp, datos).replace(os.sep, "/")
        ext = rel.rsplit(".", 1)[-1].lower() if "." in rel else ""
        if ext in SKIP_EXT:
            continue
        if ext in ("pdf", "xlsx", "docx") and FREEMAIL.search(doc_text(fp, ext)):
            ok = [q for q in ps if not FREEMAIL.search(doc_text(q, ext))]
            if not ok:
                continue
            fp = ok[len(ok) // 2]
            rel = os.path.relpath(fp, datos).replace(os.sep, "/")
        cands.append({"type": name, "n": len(ps), "path": fp, "rel": rel, "sys": system_of(rel), "ext": ext})
    by_sys = defaultdict(list)
    for c in sorted(cands, key=lambda c: (-c["n"], c["rel"])):
        by_sys[c["sys"]].append(c)
    systems = sorted(by_sys, key=lambda s: (-sum(c["n"] for c in by_sys[s]), s))
    used = defaultdict(set)
    out = []
    while len(out) < PER_COMPANY and any(by_sys.values()):
        for s in systems:
            lst = by_sys[s]
            if not lst:
                continue
            i = next((i for i, c in enumerate(lst) if c["ext"] not in used[s]), 0)
            c = lst.pop(i)
            used[s].add(c["ext"])
            out.append(c)
            if len(out) >= PER_COMPANY:
                break
    return out


def jpeg_from_pdf(pdf, dst):
    stem = dst[:-4]
    subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-singlefile", "-scale-to", str(WIDTH), "-jpeg",
                    "-jpegopt", "quality=72", pdf, stem], check=True, capture_output=True)
    return dst


def office_to_pdf(path, tmp):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, path], check=True,
                   capture_output=True, timeout=180)
    pdf = os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    if not os.path.exists(pdf):
        raise RuntimeError("LibreOffice made no PDF for " + path)
    return pdf


def read_text(path, enc=None):
    b = open(path, "rb").read()
    for e in ([enc] if enc else []) + ["utf-8", "cp1252", "latin-1"]:
        try:
            return b.decode(e)
        except (UnicodeDecodeError, LookupError):
            continue
    return b.decode("latin-1", "replace")


def clip(s, n=TEXT_MAX):
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    return s if len(s) <= n else s[:n].rstrip() + "\n…"


def strip_html(s):
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", s)
    s = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\n{3,}", "\n\n", html.unescape(s)).strip()


def mail_of(msg):
    body = ""
    try:
        part = msg.get_body(preferencelist=("plain", "html"))
        if part is not None:
            body = part.get_content()
            if part.get_content_type() == "text/html":
                body = strip_html(body)
    except (KeyError, LookupError, AttributeError):
        pass
    att = [p.get_filename() for p in msg.iter_attachments() if p.get_filename()] if msg.is_multipart() else []
    return {"from": str(msg.get("From", "")), "to": str(msg.get("To", "")), "cc": str(msg.get("Cc", "") or ""),
            "date": str(msg.get("Date", "")), "subject": str(msg.get("Subject", "")), "body": clip(body.strip(), 1800),
            "att": att[:8]}


def table_of(path):
    txt = read_text(path)
    lines = txt.splitlines()
    head = "\n".join(lines[:5])
    delim = max([";", ",", "\t", "|"], key=lambda d: head.count(d))
    rows = list(csv.reader(io.StringIO("\n".join(lines[:16])), delimiter=delim))
    return [[c[:40] for c in r[:8]] for r in rows if r], len(lines)


def slack_of(path):
    data = json.loads(read_text(path))
    if not isinstance(data, list):
        return None
    msgs = []
    for m in data[:14]:
        if not isinstance(m, dict) or not m.get("text"):
            continue
        who = (m.get("user_profile") or {}).get("real_name") or m.get("user_name") or m.get("user") or ""
        msgs.append([who, str(m.get("ts", ""))[:10], clip(m["text"], 400)])
    return msgs or None


def preview(c, cid, k, tmp):
    p, ext = c["path"], c["ext"]
    d = os.path.join(OUT, cid)
    item = {"folder": os.path.dirname(c["rel"]), "file": os.path.basename(c["rel"]), "ext": ext, "n": c["n"],
            "type": c["type"]}
    name = f"{k:02d}"
    if ext == "pdf":
        jpeg_from_pdf(p, os.path.join(d, name + ".jpg"))
        item.update(kind="img", src=f"ejemplos/{cid}/{name}.jpg")
    elif ext in ("xlsx", "xls", "docx", "doc"):
        jpeg_from_pdf(office_to_pdf(p, tmp), os.path.join(d, name + ".jpg"))
        item.update(kind="img", src=f"ejemplos/{cid}/{name}.jpg")
    elif ext in ("jpg", "jpeg", "png"):
        im = Image.open(p).convert("RGB")
        im.thumbnail((WIDTH, 1400))
        im.save(os.path.join(d, name + ".jpg"), quality=74)
        item.update(kind="img", src=f"ejemplos/{cid}/{name}.jpg")
    elif ext == "opus":
        shutil.copyfile(p, os.path.join(d, name + ".opus"))
        item.update(kind="audio", src=f"ejemplos/{cid}/{name}.opus")
    elif ext == "eml":
        with open(p, "rb") as fh:
            item.update(kind="mail", mail=mail_of(email.message_from_binary_file(fh, policy=policy.default)))
    elif ext == "mbox":
        box = mailbox.mbox(p, factory=lambda f: email.message_from_binary_file(f, policy=policy.default))
        keys = list(box.keys())
        item.update(kind="mail", mail=mail_of(box[keys[len(keys) // 2]]), count=len(keys))
    elif ext == "csv":
        rows, total = table_of(p)
        item.update(kind="table", rows=rows, lines=total)
    elif ext == "json" and (msgs := slack_of(p)):
        item.update(kind="chat", msgs=msgs)
    else:
        txt = read_text(p, "cp437" if ext == "se" else None)
        if ext == "xml" and txt.count("\n") < 3:
            try:
                txt = xml.dom.minidom.parseString(txt.encode("utf-8")).toprettyxml(indent="  ")
                txt = "\n".join(line for line in txt.splitlines() if line.strip())
            except Exception:  # noqa: BLE001 - keep the raw text if it does not parse
                pass
        item.update(kind="code", text=clip(txt))
    return item


def scrub(o):
    if isinstance(o, dict):
        return {k: scrub(v) for k, v in o.items()}
    if isinstance(o, list):
        return [scrub(v) for v in o]
    return mask(o)


def main():
    for cid, (tree, dr, fi) in B.load_trees().items():
        B.TREES[cid] = tree
    shutil.rmtree(OUT, ignore_errors=True)
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for cid in sorted(B.TREES):
            groups, datos = groups_for(cid, B.TREES[cid])
            total = sum(len(v) for v in groups.values())
            os.makedirs(os.path.join(OUT, cid), exist_ok=True)
            items = [scrub(preview(c, cid, k + 1, tmp)) for k, c in enumerate(pick(groups, datos))]
            out[cid] = {"total": total, "types": len(groups), "items": items}
            print(cid, "types:", len(groups), "files:", total, "examples:",
                  ", ".join(f"{i['kind']}:{i['ext']}" for i in items))
    js = "/* Generated by _build_ejemplos.py: example documents per company, with previews. */\n"
    js += "window.EJ=" + json.dumps({"companies": out}, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(os.path.join(HERE, "ejemplos.js"), "w", encoding="utf-8") as f:
        f.write(js)
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs)
    print("ejemplos.js", len(js.encode()), "bytes; previews", round(size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
