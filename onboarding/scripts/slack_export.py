#!/usr/bin/env python3
"""Zip Tulpwerk's Slack export (company 03) so it can be imported into a Slack workspace.

The folder `Mensajería - Slack` is a standard Slack export: users.json, channels.json,
dms.json and one folder per channel or DM with a JSON file per day. Slack imports it
as is: create a free workspace, then Workspace settings › Import/Export data › Import ›
Slack, and upload the ZIP. Then connect Slack in Talonic.

  python3 onboarding/scripts/slack_export.py [OUT.zip]   (default: onboarding/out/Tulpwerk Slack export.zip)
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = next((ROOT / "EMPRESAS").glob("03 *")) / "DATOS" / "Mensajería - Slack"


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "onboarding" / "out" / "Tulpwerk Slack export.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(SRC.rglob("*")):
            if f.is_file() and not f.name.startswith("."):
                z.write(f, f.relative_to(SRC).as_posix())
                n += 1
    print(f"wrote {out} ({n} files)")


if __name__ == "__main__":
    main()
