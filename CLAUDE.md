# CLAUDE.md

This repository holds ten fictional companies built to test Talonic (see `README.md`). Each company has the exports of its systems (`EMPRESAS/NN …/DATOS`) and the answer key (`_CONTROL`). The onboarding kit in `onboarding/` turns them into test customers. This file tells you how to set a company up in Talonic and how to run its test questions.

## Ground rules

- **Never put `_CONTROL/` into Talonic.** It is the answer key: the ground truth, the traps and the expected answers.
- **Never write a password, token or key into the repository.** The Talonic API key lives in the environment (`TALONIC_API_KEY`) and nowhere else.
- **Nothing real is created.** The companies, their people and their systems are fictional: there is no Gmail, SharePoint or ERP to connect, and none should be created. `onboarding/scripts/connect.py` stands in for the connectors.
- **Do not upload anything to Talonic yet.** The team agreed not to put the data into the platform for now. Run `connect.py` without `--upload`, which only shows the plan and the cost, and do not call Talonic tools that create sources or add documents (`talonic_request_upload`, `talonic_sources_import`…), until the person says the team has agreed.
- **Ingesting costs money:** €0.10 per page, and €0.10 per agent question. Before you connect or import anything:
  - say what it will cost, using the `pages` figures in `onboarding/companies.json`;
  - start with the sources the cheapest questions need (section 3 of the company's card, `--cheapest`; it leaves out the permission questions);
  - get a yes before any ingest above €50 (`connect.py` stops there unless it gets `--yes`).
- **One company per workspace**, so answers never mix companies.
- **Do not edit `DATOS` or `_CONTROL` by hand.** They come from the generators (`README.md` › Regenerate).

## Set up a company ("set up company 05", "onboard Wisłotrans")

1. **Read.** Read `onboarding/README.md` and the company's card (`onboarding/NN-<name>.md`). The same facts are in `onboarding/companies.json`: each source with the system it stands for, its documents, pages and cost, and the sources each question needs.
2. **The workspace.** The person signs up a Talonic workspace with the company name, as one of the personas on the card, with an email they control. Do not sign up in someone's name. If the Talonic MCP server is connected to that workspace, you can create its API key with `talonic_create_api_key` (ask first); hand the key to the person once and tell them to `export TALONIC_API_KEY=...`. Never repeat it or write it to a file.
3. **Show the plan and the cost:**
   ```bash
   python3 onboarding/scripts/connect.py --company 05 --list
   python3 onboarding/scripts/connect.py --company 05 --cheapest
   ```
   Other picks: `--first`, `--question QNN`, `--source "LABEL"`, `--all`. Cheaper: `--batch` (half price, within 48 hours), `--since YYYY-MM-DD` (mail only).
4. **Connect, only once the team has agreed to upload.** The same command with `--upload`. Each folder of the export becomes a Talonic source with its name, and its files are uploaded into it. Run it again if it stops: it resumes.
5. **Watch the ingest** with `talonic_ingest_queue_status`, or in the app (Sources); `connect.py` with the same choice and `--check` shows what Talonic made of each document. Ask questions once the documents are processed.

To try every kind of file before a whole company, `connect.py --sample` plans 25 files of all ten companies (`onboarding/sample.json`, about €11). With `--upload` they go into a test workspace, never a company's, since they mix companies.

## Run the test questions ("run the questions of 05")

1. **Pick the questions.** Read `onboarding/test-cases/NN.json`. Unless told otherwise, ask only the questions whose sources are connected; `companies.json` › `cases[].sources` lists them per question.
2. **Ask each one** with `talonic_ask`. If it answers `processing`, poll `talonic_get_answer`.
3. **Grade it** against `answer`:
   - **pass:** every figure, document number and name of the expected answer is there, and nothing in the answer is wrong;
   - **partial:** some of it is there;
   - **fail:** wrong or missing.
   Number formats may differ (`1.234,56` and `1,234.56` are the same figure). A plausible but different figure is a fail.
4. **Permission questions** (type `Permissions`) only count when asked logged in as the person they name, in a workspace that limits what that person sees (uploaded documents are visible to the whole workspace). Otherwise mark them `skipped (needs that login)`.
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
| `onboarding/companies.json` | sources, systems, costs, personas, sources per question, questions to start with |
| `onboarding/sample.json` | 25 files of every kind, from all ten companies, for `connect.py --sample` |
| `onboarding/scripts/` | `connect.py` (connects a company's sources), and `inventory.py`, `build_manifest.py`, `build_cards.py`, which build the cards |
| `EMPRESAS/_COMUN/generadores/` | the generators of `DATOS` and `_CONTROL` |
