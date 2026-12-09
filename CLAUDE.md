# CLAUDE.md

This repository holds ten fictional companies built to test Talonic (see `README.md`). Each company has the exports of its systems (`EMPRESAS/NN …/DATOS`) and the answer key (`_CONTROL`). The onboarding kit in `onboarding/` turns them into test customers. This file tells you how to set a company up in Talonic and how to run its test questions.

## Ground rules

- **Never put `_CONTROL/` into Talonic.** It is the answer key: the ground truth, the traps and the expected answers.
- **Never write a password, token or key into the repository.** Credentials come from the person you work with; keep them in environment variables or in `~/talonic-sql-credentials.json`.
- **Ingesting costs money:** €0.10 per page, and €0.10 per agent question. Before you connect or import anything:
  - say what it will cost, using the `pages` figures in `onboarding/companies.json`;
  - start with the sources the first questions need (section 3 of the company's card);
  - get a yes before any ingest above €50.
- **One company per workspace.** If several companies share a workspace, keep them apart with `talonic_create_account`.
- **Do not edit `DATOS` or `_CONTROL` by hand.** They come from the generators (`README.md` › Regenerate).

## Set up a company ("set up company 05", "onboard Wisłotrans")

1. **Read.** Read `onboarding/README.md` and the company's card (`onboarding/NN-<name>.md`). The same facts are in `onboarding/companies.json`: each source with its `home`, its `connector` and the script that loads it (`load`).
2. **Ask which accounts exist.** These are the test Google or Microsoft 365 user, the PostgreSQL server and the rclone remotes. Section 1 of `onboarding/README.md` lists what each company needs. Do not create accounts in someone's name.
3. **Load the data**, dry run first. Each script shows what it will do with `--dry-run`:
   - `onboarding/scripts/sql_load.py` puts the business-system tables in PostgreSQL;
   - `mail_import.py` puts the mail in the test mailbox;
   - `upload_files.py` puts the folders in the drive;
   - `slack_export.py` builds the Slack export for company 03.
4. **Connect in Talonic.** If the Talonic MCP server is connected:
   - **Browser sign-in connectors** (Gmail, Outlook, Google Drive, SharePoint, OneDrive, Teams, Slack, HubSpot):
     1. Call `talonic_integrations_connect`.
     2. Give the person the `authorize_url`. They open it signed in to Talonic as the persona, then sign in as the test user.
     3. Poll `talonic_integrations_connect_status`.
   - **SQL database:** credentials never pass through you. Tell the person what to type in the Talonic web app:
     - host and port;
     - the database name from the card;
     - user `cNN_reader`;
     - the password, which is in the credentials file of whoever ran `sql_load.py`.
   - **Then:**
     - list the connections with `talonic_sources_connections`;
     - pick only the folders or labels you agreed on with `talonic_sources_browse` and `talonic_sources_import`;
     - watch progress with `talonic_ingest_queue_status`.

   Without the MCP server, give the person the steps of section 3 of `onboarding/README.md`.

## Run the test questions ("run the questions of 05")

1. **Pick the questions.** Read `onboarding/test-cases/NN.json`. Unless told otherwise, ask only the questions whose sources are connected; `companies.json` › `cases[].sources` lists them per question.
2. **Ask each one** with `talonic_ask`. If it answers `processing`, poll `talonic_get_answer`.
3. **Grade it** against `answer`:
   - **pass:** every figure, document number and name of the expected answer is there, and nothing in the answer is wrong;
   - **partial:** some of it is there;
   - **fail:** wrong or missing.
   Number formats may differ (`1.234,56` and `1,234.56` are the same figure). A plausible but different figure is a fail.
4. **Permission questions** (type `Permissions`) only count when asked logged in as the person they name. Otherwise mark them `skipped (needs that login)`.
5. **Write the report** to `onboarding/results/NN-YYYY-MM-DD.md`. It has:
   - one row per question: id, verdict, a short quote of Talonic's answer, and what was missing or wrong;
   - the totals;
   - the credits spent.
   Commit it only if asked.

## Where things are

| Path | What |
|---|---|
| `EMPRESAS/NN …/README.md` | company profile and its sources |
| `EMPRESAS/NN …/DATOS/<source>/` | the files of one system, as it exports them |
| `EMPRESAS/NN …/_CONTROL/` | answer key (Spanish): ground truth, traps, questions |
| `onboarding/NN-<name>.md` | onboarding card: sign-up, sources, cost, questions (English) |
| `onboarding/test-cases/NN.json` | the questions and expected answers (English) |
| `onboarding/companies.json` | sources, homes, connectors, costs, personas, sources per question |
| `onboarding/scripts/` | `sql_load.py`, `mail_import.py`, `upload_files.py`, `slack_export.py`, and the builders of the cards |
| `EMPRESAS/_COMUN/generadores/` | the generators of `DATOS` and `_CONTROL` |
