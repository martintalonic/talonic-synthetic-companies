#!/usr/bin/env python3
"""Copy a company's document folders into its cloud drive with rclone.

Which folder goes where is in onboarding/companies.json ("home"): the company's own
drive folders go to the root of its Google Drive, SharePoint library or OneDrive;
exports of systems that Talonic cannot connect to (e-invoice archives, scans, bank
statements...) go to a folder named after the system in the same drive; the PDFs of
systems loaded into SQL (invoices, payslips) too; Meet transcripts become Google Docs
in "Meet Recordings"; Teams transcripts go to OneDrive "Recordings".

Set up rclone once (https://rclone.org/install/), then create one remote per drive,
signing in as the test user in the browser:
  rclone config create gdrive drive                 # Google Drive
  rclone config create sharepoint onedrive          # choose the company's SharePoint site
  rclone config create onedrive onedrive            # the test user's OneDrive

  python3 onboarding/scripts/upload_files.py --company 05 --sharepoint sharepoint: --onedrive onedrive: --dry-run
  python3 onboarding/scripts/upload_files.py --company 01 --gdrive gdrive:"Brote Sur"
  python3 onboarding/scripts/upload_files.py --company 05 --sharepoint sharepoint: --only "Escaneos - CMR POD"

--dry-run prints the rclone commands and asks rclone to only list what it would copy.
"""
import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--company", required=True)
    ap.add_argument("--gdrive", help="rclone remote (and folder) for Google Drive, e.g. gdrive: or gdrive:Brote Sur")
    ap.add_argument("--sharepoint", help="rclone remote for the company's SharePoint library")
    ap.add_argument("--onedrive", help="rclone remote for the test user's OneDrive")
    ap.add_argument("--only", action="append", help="source name(s) to copy, as in the README Sources table")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    comps = json.loads((ROOT / "onboarding" / "companies.json").read_text())
    c = next((c for c in comps if c["id"] == a.company), None)
    if not c:
        sys.exit(f"unknown company {a.company}")
    remotes = {"Google Drive": a.gdrive, "SharePoint": a.sharepoint, "OneDrive": a.onedrive}

    jobs = []
    for s in c["sources"]:
        if a.only and s["source"] not in a.only:
            continue
        if s.get("load") == "rclone":
            drive = s["connector"]
            sub = s["home"].split(" › ", 1)[1] if " › " in s["home"] else ""
            extra = []
        elif s.get("load") == "sql_load.py":
            others = sum(n for x, n in s["types"].items() if x not in ("csv", "xlsx"))
            if not others:
                continue
            drive = "Google Drive" if c["stack"] == "google" else "SharePoint"
            sub = s["source"].replace(" / ", " - ")
            extra = ["--exclude", "*.csv", "--exclude", "*.xlsx"]
        else:
            continue
        if "Meet" in s["home"]:
            extra += ["--drive-import-formats", "docx"]
        jobs.append((s["source"], drive, sub, extra, s["files"], s["pages"]))

    missing = sorted({d for _, d, *_ in jobs if not remotes[d]})
    if missing:
        print("Needs a remote for: " + ", ".join(missing) + " (--gdrive / --sharepoint / --onedrive)")
        for src, d, sub, *_ in jobs:
            print(f"  {src:40s} → {d}{' › ' + sub if sub else ''}")
        sys.exit(1)

    for src, drive, sub, extra, files, pages in jobs:
        local = ROOT / next(s["path"] for s in c["sources"] if s["source"] == src)
        r = remotes[drive]
        dest = r if not sub else (r + sub if r.endswith(":") else r.rstrip("/") + "/" + sub)
        cmd = ["rclone", "copy", str(local), dest, "--progress", "--exclude", ".DS_Store"] + extra
        if a.dry_run:
            cmd.append("--dry-run")
        print(f"\n# {src}: {files} files (≈ {pages} pages to ingest)\n" + " ".join(shlex.quote(x) for x in cmd), flush=True)
        if a.dry_run and not shutil_which("rclone"):
            continue
        res = subprocess.run(cmd)
        if res.returncode:
            sys.exit(res.returncode)


def shutil_which(x):
    import shutil
    return shutil.which(x)


if __name__ == "__main__":
    main()
