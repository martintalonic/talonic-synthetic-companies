#!/usr/bin/env python3
"""Measure every source of the ten companies: files, documents, pages and table rows.

Talonic charges ingestion per page (talonic_get_pricing: EUR 0.10 per page in real
time, half in batch). This script counts what connecting each source with connect.py
would send, so a tester can pick a small, cheap slice first.

How pages are counted: the way Talonic counted them for the format sample of
10 Dec 2026 (onboarding/results/sample-2026-12-10.md), not a rule Talonic publishes:
  PDF                    its real page count
  JPG / JPEG             1 page
  DOCX                   one page per 3,000 characters (Talonic reads it as a printed document)
  CSV, XLSX, XML, JSON,  one page per 50,000 characters of text, at least 1 per file
  VTT, TXT, OFX…         (Talonic counted 31,396 characters as 1 page and 77,473 as 2)
  Email                  1 page for the mail, 1 for each message nested in it, and each
                         attachment by its own rule (a message exported twice, as .eml and
                         in a Takeout .mbox, counts once)
  Signed .p7m            the pages of the signed content (XML or PDF)
  OPUS (voice notes)     not sent, so not counted

Usage:  python3 onboarding/scripts/inventory.py   (from the repository root)
Writes: onboarding/inventory.json
"""
import csv
import email
import io
import json
import math
import re
import sys
import urllib.parse
import zipfile
from email import policy
from pathlib import Path

import openpyxl
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
EMP = ROOT / "EMPRESAS"
CHARS_PER_PAGE = 50000  # text and tables, as Talonic counted them
PRINTED_CHARS_PER_PAGE = 3000  # DOCX, which Talonic reads as a printed document
BIG_TABLE_ROWS = 5000

csv.field_size_limit(sys.maxsize)


def text_pages(n_chars):
    return max(1, math.ceil(n_chars / CHARS_PER_PAGE))


def printed_pages(n_chars):
    return max(1, math.ceil(n_chars / PRINTED_CHARS_PER_PAGE))


def pdf_pages(data):
    try:
        return len(PdfReader(io.BytesIO(data)).pages)
    except Exception:
        return 1


def xlsx_stats(data):
    """(rows, chars) over every sheet."""
    rows = chars = 0
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception:
        return 0, len(data) // 4
    for ws in wb.worksheets:
        for r in ws.iter_rows(values_only=True):
            vals = [v for v in r if v is not None and v != ""]
            if vals:
                rows += 1
                chars += sum(len(str(v)) + 1 for v in vals)
    return rows, chars


def csv_stats(data):
    txt = data.decode("utf-8-sig", errors="replace")
    lines = [l for l in txt.splitlines() if l.strip()]
    return max(0, len(lines) - 1), len(txt)


def docx_chars(data):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8", errors="replace")
        return len(re.sub(r"<[^>]+>", "", xml))
    except Exception:
        return len(data) // 4


def file_stats(name, data):
    """-> dict(pages, rows, chars, audio)."""
    ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if name.lower().endswith(".xml.p7m"):
        ext = "xml"
    if ext == "pdf":
        return {"pages": pdf_pages(data)}
    if ext in ("jpg", "jpeg", "png", "tif", "tiff"):
        return {"pages": 1}
    if ext == "opus":
        return {"pages": 0, "audio": 1}
    if ext == "xlsx":
        rows, chars = xlsx_stats(data)
        return {"pages": text_pages(chars), "rows": rows, "chars": chars}
    if ext in ("csv", "tsv"):
        rows, chars = csv_stats(data)
        return {"pages": text_pages(chars), "rows": rows, "chars": chars}
    if ext == "docx":
        return {"pages": printed_pages(docx_chars(data))}
    if ext == "eml":
        return eml_stats(data)
    if ext == "p7m":
        # signed envelope: the readable content is about the size of the file
        inner = name[:-4].lower()
        if inner.endswith(".pdf"):
            return {"pages": max(1, len(data) // 60000)}
        return {"pages": text_pages(len(data))}
    # xml, json, vtt, txt, ofx, n43, se, mbox handled elsewhere
    return {"pages": text_pages(len(data.decode("utf-8", errors="replace")))}


SEEN_IDS = set()  # a mailbox exported twice (.eml and Takeout .mbox) is counted once


def msg_pages(msg):
    """Pages of one email: 1 for the mail and for each message nested in it, plus each attachment."""
    pages, attach = 1, 0
    for part in msg.walk():
        if part is not msg and part.get_content_type() == "message/rfc822":
            pages += 1
            continue
        fn = part.get_filename()
        if not fn or part.is_multipart():
            continue
        payload = part.get_payload(decode=True) or b""
        pages += file_stats(fn, payload).get("pages", 0)
        attach += 1
    return {"pages": pages, "attachments": attach}


def msg_stats(msg):
    mid = (msg.get("Message-ID") or "").strip()
    if mid and mid in SEEN_IDS:
        return {"pages": 0, "messages": 0, "attachments": 0}
    SEEN_IDS.add(mid)
    return dict(msg_pages(msg), messages=1)


def eml_stats(data):
    return msg_stats(email.message_from_bytes(data, policy=policy.default))


def sources(company_dir):
    """Rows of the README's Sources table: (label, folder, system, connector)."""
    out = []
    for line in (company_dir / "README.md").read_text().splitlines():
        m = re.match(r"^\| \[([^\]]+)\]\((DATOS/[^)]+)\) \| (.+?) \| .+? \| (.+?) \|$", line)
        if m:
            out.append((m.group(1), urllib.parse.unquote(m.group(2)), m.group(3), m.group(4)))
    return out


def main():
    import connect  # what each source sends to Talonic (connect.py), counted here
    result = []
    for cdir in sorted(p for p in EMP.iterdir() if re.match(r"^\d\d ", p.name)):
        comp = {"id": cdir.name[:2], "folder": cdir.name, "sources": []}
        for label, rel, system, connector in sources(cdir):
            folder = cdir / rel
            src = {"source": label, "path": f"EMPRESAS/{cdir.name}/{rel}", "system": system,
                   "connector": connector, "files": 0, "bytes": 0, "documents": 0, "pages": 0, "messages": 0,
                   "converted": {}, "skipped": {}, "table_rows": 0, "big_tables": [], "types": {}}
            for f in sorted(folder.rglob("*")):
                if f.is_file() and not f.name.startswith("."):
                    src["files"] += 1
                    src["bytes"] += f.stat().st_size
                    ext = f.suffix.lower().lstrip(".")
                    src["types"][ext] = src["types"].get(ext, 0) + 1
            for x in connect.items(folder):
                if "skip" in x:
                    src["skipped"][x["skip"]] = src["skipped"].get(x["skip"], 0) + 1
                    continue
                src["documents"] += 1
                src["pages"] += x["pages"]
                src["messages"] += x["name"].lower().endswith(".eml")
                if x["how"] != "as-is":
                    src["converted"][x["how"]] = src["converted"].get(x["how"], 0) + 1
                if x.get("rows") is not None:
                    src["table_rows"] += x["rows"]
                    if x["rows"] >= BIG_TABLE_ROWS:
                        src["big_tables"].append({"file": x["rel"], "rows": x["rows"], "pages": x["pages"]})
            comp["sources"].append(src)
            print(f"{cdir.name[:2]} {label:45s} {src['documents']:5d} docs {src['pages']:6d} pages", flush=True)
        result.append(comp)
    out = ROOT / "onboarding" / "inventory.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
