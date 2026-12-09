# Onboarding kit: set up a synthetic company in Talonic

Use any of the ten synthetic companies as a customer that signs up for Talonic. You create the account, connect "your" mail, drive and ERP, then ask the agent questions whose exact answers are known.

What is in this folder:

- **One card per company** (table below): who signs up, where each source lives and how to connect it, what ingesting it costs, and the test questions with their expected answers.
- [`test-cases/NN.json`](test-cases): the same questions as JSON, 232 in total, for running them with an agent.
- [`companies.json`](companies.json): everything in the cards, for scripts and agents.
- [`scripts/`](scripts): the scripts that load the data into real accounts.
- [`../CLAUDE.md`](../CLAUDE.md): instructions for Claude Code, so it can do the setup and run the questions for you.

<!-- companies:start -->
| | Company | Office tools | Sources | Mailboxes | SQL databases | Pages ≈ | Full ingest ≈ | Questions |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 01 | [Brote Sur Comunicación S.R.L.](01-brote-sur-comunicacion.md) | Google | 6 | 3 | 2 | 11,448 | €1,145 | 22 |
| 02 | [Kleinert & Vogt Präzisionsteile GmbH](02-kleinert-vogt-praezisionsteile.md) | Microsoft 365 | 8 | 8 | 4 | 8,522 | €852 | 24 |
| 03 | [Tulpwerk Software B.V.](03-tulpwerk-software.md) | Google | 8 | 4 | 3 | 10,074 | €1,007 | 25 |
| 04 | [Delorme & Vasseur Conseil](04-delorme-vasseur-conseil.md) | Microsoft 365 | 7 | 6 | 3 | 3,045 | €304 | 24 |
| 05 | [Wisłotrans Logistyka Sp. z o.o.](05-wislotrans-logistyka.md) | Microsoft 365 | 8 | 3 | 4 | 9,304 | €930 | 23 |
| 06 | [Construtora Serra do Ipê Ltda.](06-construtora-serra-do-ipe.md) | Google | 7 | 4 | 1 | 4,137 | €414 | 22 |
| 07 | [Medivalle Forniture Medicali S.r.l.](07-medivalle-forniture-medicali.md) | Microsoft 365 | 5 | 4 | 1 | 4,638 | €464 | 23 |
| 08 | [Calderbrook Lettings & Estates Ltd](08-calderbrook-lettings-and-estates.md) | Microsoft 365 | 6 | 4 | 3 | 7,046 | €705 | 23 |
| 09 | [Lindqvist Nordic Group AB](09-lindqvist-nordic-group.md) | Microsoft 365 | 10 | 6 | 3 | 3,083 | €308 | 24 |
| 10 | [Almacenes Garbí Distribución S.L.](10-almacenes-garbi-distribucion.md) | Google | 7 | 4 | 2 | 24,083 | €2,408 | 22 |
| | **Total** | | 72 | | 26 | **85,380** | **€8,538** | 232 |
<!-- companies:end -->

## 1. What is missing to "click and connect"

The export is a set of folders on GitHub. Talonic's connectors read real accounts (a Gmail inbox, a SharePoint site, a database), so each folder first needs a home in a real account. This is the plan for every kind of source:

| Kind of source | Home for the test | Talonic connector | Loaded with |
|---|---|---|---|
| Mail exported from Gmail (01, 03, 06, 10) | a Google mailbox for the company; each original mailbox becomes a label | Gmail | `mail_import.py` |
| Mail exported from Outlook (02, 04, 05, 07, 08, 09) | a Microsoft 365 mailbox for the company; each original mailbox becomes a folder | Outlook | `mail_import.py` |
| Google Drive, SharePoint and OneDrive folders | the same account's drive | Google Drive / SharePoint / OneDrive | `upload_files.py` (rclone) |
| Systems Talonic cannot connect to (e-invoice archives, scans, bank statements, PEC, WhatsApp…) | a folder named after the system in the company's drive, the way small companies keep exports | Google Drive / SharePoint | `upload_files.py` |
| Tables of business systems: ERP (SAP, Comarch, TeamSystem, Sienge, Fortnox), TMS, GPS, accounting, HR, time tracking, shop | PostgreSQL: one database per system, one read-only login per company | SQL database | `sql_load.py` |
| Meet transcripts (01) | Google Drive › Meet Recordings, as Google Docs | Google Drive | `upload_files.py` |
| Teams transcripts (02, 04) | OneDrive › Recordings (Teams cannot import past meetings) | OneDrive | `upload_files.py` |
| Slack (03) | a free Slack workspace, importing the export | Slack | `slack_export.py` |
| HubSpot (02, 03) | a free HubSpot portal, importing the CSVs; fallback: tables in the SQL database | HubSpot | HubSpot's import |

Accounts to create once (they belong to Talonic, not to this repository):

- **4 Google accounts**, for 01, 03, 06 and 10: users on a test Google Workspace domain, or plain Gmail accounts.
- **6 Microsoft 365 users**, for 02, 04, 05, 07, 08 and 09, plus a SharePoint site each (or one site with a folder per company).
- **1 PostgreSQL server** that Talonic can reach: Railway, Supabase, Neon, RDS or any other.
- Optional: 1 Slack workspace (03) and 2 HubSpot portals (02, 03).

Give each account the name of the person who signs up (the card says who), so the mailbox, the drive and the Talonic login match.

## 2. Load the data

You need Python 3 (`pip install -r requirements.txt` at the repository root), `psql` and [rclone](https://rclone.org/install/).

**Business-system tables → PostgreSQL.** One command loads all ten companies (or `--companies 05 02`). It creates one database per system, such as `c05_tms_kursplan` or `c02_erp_sap_business_one`, with one typed table per export: monthly files are merged and amounts and dates are real numbers and dates. It also creates a read-only login per company, `c05_reader`, that sees only that company's databases.

```bash
python3 onboarding/scripts/sql_load.py --url 'postgresql://ADMIN:PASSWORD@HOST:5432/postgres'
```

The reader passwords go to `~/talonic-sql-credentials.json`; never commit that file. If the host gives you a single database (Supabase), add `--single-db synthetic`: each system becomes a schema instead. It was tested on PostgreSQL 16: 26 databases, about 264,000 rows. As a check, SQL on `c02_erp_sap_business_one` gives Kleinert & Vogt's 2025 revenue exactly as the answer key: EUR 42.427.331,59.

**Mail → Gmail or Outlook.** The script uses IMAP and keeps each message's date, sender, recipients and attachments. `--dry-run` shows what would be loaded, and `--since 2026-11-01` loads one month only. If it stops, run it again and it picks up where it left off.

```bash
python3 onboarding/scripts/mail_import.py --company 01 --host imap.gmail.com --user TEST_USER@gmail.com --password 'APP PASSWORD'
python3 onboarding/scripts/mail_import.py --company 05 --user TEST_USER@TENANT.onmicrosoft.com --ms-client-id APP_ID
```

Gmail needs IMAP on and an app password. Microsoft 365 needs an app registration in Entra ID (public client flows on, delegated permission `IMAP.AccessAsUser.All`); the script then shows a code to sign in with.

**Folders → Google Drive, SharePoint, OneDrive.** Create the rclone remotes once (`rclone config create gdrive drive`, `rclone config create sharepoint onedrive`, `rclone config create onedrive onedrive`, signing in as the test user), then:

```bash
python3 onboarding/scripts/upload_files.py --company 01 --gdrive 'gdrive:Brote Sur'
python3 onboarding/scripts/upload_files.py --company 05 --sharepoint sharepoint: --onedrive onedrive: --only 'Escaneos - CMR POD'
```

**Slack (03).** `python3 onboarding/scripts/slack_export.py` writes `onboarding/out/Tulpwerk Slack export.zip`; import it in the new workspace (Workspace settings › Import/Export data › Import).

## 3. Sign up and connect

1. Sign up in Talonic as the persona the card suggests, with the company name from the card.
2. Connect the sources of section 2 of the card. Gmail, Outlook, Google Drive, SharePoint, OneDrive, Slack and HubSpot are a browser sign-in as the test user. For the SQL database, type host, port, database, user `cNN_reader` and its password in the Talonic web app: one connection per database.
3. Start with the sources the first questions need (section 3 of the card), not with everything.

## 4. Ask the agent

Ask the questions in section 4 of the card and compare with the expected answers. A pass needs the same figures, documents and names. Permission questions check what a person must **not** see, so ask those logged in as that person. Claude Code can run the whole list through Talonic's MCP and write a report: see [`../CLAUDE.md`](../CLAUDE.md).

## Cost

Talonic's price list (`talonic_get_pricing`, 9 Dec 2026): **€0.10 per page ingested** in real time, half in batch, and €0.10 per agent question. Ingesting all ten companies would be about **85,000 pages, ≈ €8,500** (€4,300 in batch). The tables above give it per company, and each card gives it per source and per question.

How pages are estimated by `scripts/inventory.py`; this is not Talonic's own rule:

- **PDF:** its real page count.
- **Email:** 1 page, plus the pages of its attachments. A message exported twice (as `.eml` and in a Takeout `.mbox`) counts once.
- **Image:** 1 page.
- **Tables and other text:** one page per 3,000 characters.

Watch the big tables. If they are read as documents, one export can cost as much as a whole mailbox. The `ps_order_detail` CSV of PrestaShop (company 10) has 20,347 rows, about 1,866 pages (≈ €187). That is the same effect as the CSV attachment that cost $60–76 in the Gmail test. Open question for the team: is a table connected through the SQL connector billed per page, per row or per cell? The answer decides whether ERP data should come in through SQL or as files.

## Known gaps

- **Answers that rely on ground truth only.** Some answers name the ground truth (`_CONTROL/verdad/…`) as evidence. Talonic will never see those tables: the answer has to be built from the documents.
- **Sources taken from traps.** For a few questions of 02 and 07, the key names only a trap. The card then lists the sources described in that trap, or none.
- **HubSpot and Slack** need their own free accounts. Without them, use the SQL fallback (HubSpot) or skip the Slack questions of 03.

## Regenerate

```bash
python3 onboarding/scripts/inventory.py        # pages and rows per source  -> inventory.json
python3 onboarding/scripts/build_manifest.py   # homes, connectors, costs    -> companies.json
python3 onboarding/scripts/build_cards.py      # the ten cards and the tables above
```
