# Onboarding kit: set up a synthetic company in Talonic

Use any of the ten synthetic companies as a customer that signs up for Talonic. Everything is fictional: no real mailbox, drive or ERP stands behind them, so nothing outside Talonic has to be created. You create a Talonic workspace for the company, connect its systems with one script that uploads each export folder as a Talonic source, and ask the agent questions whose exact answers are known.

What is in this folder:

- **One card per company** (table below): who signs up, the sources and what they cost, the questions to start with, and every test question with its expected answer.
- [`scripts/connect.py`](scripts/connect.py): stands in for the connectors. It plans, and once agreed uploads, a company's sources into its Talonic workspace.
- [`test-cases/NN.json`](test-cases): the questions as JSON, 232 in total, for running them with an agent.
- [`companies.json`](companies.json): everything in the cards, for scripts and agents.
- [`../CLAUDE.md`](../CLAUDE.md): instructions for Claude Code, so it can do the setup and run the questions for you.

<!-- companies:start -->
| | Company | Sources | Documents | Pages ≈ | Full ingest ≈ | Cheapest 3 ≈ | First questions ≈ | Questions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 01 | [Brote Sur Comunicación S.R.L.](01-brote-sur-comunicacion.md) | 6 | 4,019 | 10,521 | €1,052 | €362 | €482 | 22 |
| 02 | [Kleinert & Vogt Präzisionsteile GmbH](02-kleinert-vogt-praezisionsteile.md) | 8 | 2,205 | 3,407 | €341 | €10 | €157 | 24 |
| 03 | [Tulpwerk Software B.V.](03-tulpwerk-software.md) | 8 | 2,501 | 3,860 | €386 | €26 | €193 | 25 |
| 04 | [Delorme & Vasseur Conseil](04-delorme-vasseur-conseil.md) | 7 | 982 | 2,072 | €207 | €1.00 | €106 | 24 |
| 05 | [Wisłotrans Logistyka Sp. z o.o.](05-wislotrans-logistyka.md) | 8 | 2,306 | 5,795 | €580 | €9.30 | €425 | 23 |
| 06 | [Construtora Serra do Ipê Ltda.](06-construtora-serra-do-ipe.md) | 7 | 2,054 | 3,046 | €305 | €37 | €305 | 22 |
| 07 | [Medivalle Forniture Medicali S.r.l.](07-medivalle-forniture-medicali.md) | 5 | 1,835 | 2,631 | €263 | €32 | €215 | 23 |
| 08 | [Calderbrook Lettings & Estates Ltd](08-calderbrook-lettings-and-estates.md) | 6 | 1,565 | 5,533 | €553 | €8.10 | €356 | 23 |
| 09 | [Lindqvist Nordic Group AB](09-lindqvist-nordic-group.md) | 10 | 1,482 | 2,140 | €214 | €9.50 | €202 | 24 |
| 10 | [Almacenes Garbí Distribución S.L.](10-almacenes-garbi-distribucion.md) | 7 | 5,649 | 14,395 | €1,440 | €11 | €1,436 | 22 |
| | **Total** | 72 | 24,598 | **53,400** | **€5,340** | | | 232 |
<!-- companies:end -->

*Cheapest 3* is what the sources of the company's three cheapest questions cost, and *First questions* what the sources of each persona's first question cost (section 3 of each card), at real-time rates. Both leave out the permission questions, which only count when asked logged in as that person (see *Known gaps*).

## 1. Sign up

1. **One Talonic workspace per company**, so answers never mix companies. Sign up with the company name from the card, as one of the people the card lists. They are fictional: use an email you control, such as a `+` alias of your own (`you+wislotrans@yourcompany.com`).
2. **An API key** for that workspace, from the app's API key settings (or ask Claude Code, which can create one with `talonic_create_api_key`). Put it in your shell, never in a file of this repository:

```bash
export TALONIC_API_KEY=tlnc_...
```

If your workspace has its own address (`app-<name>.talonic.com`), the key only works there: also `export TALONIC_API_URL=https://app-<name>.talonic.com`.

## 2. Connect the sources

**For now nothing is uploaded.** The team agreed not to put the data into Talonic yet. Without `--upload`, the script only shows what it would send and what that would cost.

You need Python 3, the packages of `requirements.txt` (`pip install -r requirements.txt`, for the page estimate) and openssl, which macOS and Linux already have. From the repository root:

```bash
python3 onboarding/scripts/connect.py --company 05 --list
python3 onboarding/scripts/connect.py --company 05 --cheapest
```

`--list` shows the company's sources, what each costs and which questions need it. `--cheapest` plans what the three cheapest questions need, and `--first` what each persona's first question needs: documents, pages and cost, without uploading anything and without an API key.

Once the team agrees to upload, the same command with `--upload` sends it, using the key of step 1:

```bash
python3 onboarding/scripts/connect.py --company 05 --cheapest --upload
```

What the script does:

- **One Talonic source per folder of the export**, with the folder's name: "Correo - Outlook", "TMS - KursPlan", "Escaneos - CMR POD". It stands in for the connector a real customer would use, which the card names in its *Real customer* column (Outlook, SharePoint, or Upload for a system Talonic cannot connect to).
- **The files go up as the systems exported them**: mail as emails with their attachments, ERP, TMS and accounting tables as CSV and XLSX, scans as PDF and JPG.
- **Each document carries metadata**: the company, the source, the system, the connector it stands for, and its path in the export.
- **A few formats change on the way**, because Talonic does not read them:
  - Google Takeout `.mbox` files become one `.eml` per message (all the mail of 06 and 10 comes this way);
  - signed `.p7m` files go in as their signed content, the FatturaPA XML or the PDF (07);
  - `.vtt`, `.ofx`, `.n43` and `.se` files go in as text;
  - voice notes (`.opus`) are left out: Talonic does not read audio, and no test question needs them.
- **It asks before spending**: nothing goes out without `--upload`, and above an estimated €50 it stops unless you add `--yes`.
- **Run it again and it resumes**: it skips what is already uploaded. Talonic also refuses a file it already has.

Other ways to pick what to connect: `--question Q07` (what one question needs), `--source "TMS - KursPlan"` (repeatable) and `--all`. `--batch` halves the price, with results within 48 hours, and `--since 2026-11-01` sends only the mail from that day on.

After an upload, `--check` with the same choice shows what Talonic made of each document: its status, the pages Talonic counted against the script's estimate, the type and language it detected and how many fields it extracted. It only reads.

### A sample of every kind of file

Before connecting whole companies, `--sample` tries every kind of file at once: 25 files from the ten companies (`onboarding/sample.json`), with mail, e-invoices in XML, chats, meeting transcripts, bank files, scans and photos, tables and PDFs, in nine languages. They count 43 pages, about €4, and go into one source, "Format sample".

```bash
python3 onboarding/scripts/connect.py --sample
python3 onboarding/scripts/connect.py --sample --upload     # into a test workspace, never a company's
python3 onboarding/scripts/connect.py --sample --check
```

The sample mixes companies, so it goes into a test workspace of its own, not into one of the companies' workspaces.

**Without the script.** In the Talonic app, open Sources and drop a folder of the export on the upload zone, typing the folder's name in *Tag this upload*. That works for every source except the `.mbox` and `.p7m` files above.

## 3. Ask the agent

Ask the questions in section 4 of the card and compare with the expected answers. A pass needs the same figures, documents and names. Claude Code can run the whole list through Talonic's MCP and write a report: see [`../CLAUDE.md`](../CLAUDE.md).

## Cost

Talonic's price list (`talonic_get_pricing`, 9 Dec 2026): **€0.10 per page ingested** in real time, half in batch, and €0.10 per agent question. Ingesting all ten companies would be about **53,400 pages, ≈ €5,340** (€2,670 in batch), in about 24,600 documents. The table above gives it per company, and each card gives it per source and per question.

Pages are counted by `scripts/inventory.py` the way Talonic counted them for the [format sample](results/sample-2026-12-10.md) of 10 Dec 2026. Talonic does not publish the rule:

- **PDF:** its real page count.
- **Image:** 1 page.
- **Word (DOCX):** one page per 3,000 characters, like a printed page.
- **Tables and other text** (CSV, XLSX, XML, JSON, TXT…): one page per 50,000 characters, at least 1 per file. Talonic counted a file of 31,396 characters as 1 page and one of 77,473 as 2, so the real figure lies between 43,430 and 77,473.
- **Email:** 1 page for the mail and for each message nested in it, plus its attachments, each by its own rule. Talonic files every attachment as a document of its own. A message exported twice counts once, and is sent once.

Before 10 Dec the estimate counted tables and text as printed pages (one per 3,000 characters): 85,356 pages, ≈ €8,536. The biggest table, the `ps_order_detail` CSV of PrestaShop (company 10, 20,347 rows), went from 1,866 pages to 112.

**Check what Talonic bills first.** That is how Talonic counted pages, not proof of what it charges: the test workspace is on the free tier and charged nothing. In a workspace that is billed, note the credit balance (`talonic_get_balance`), connect a small source, wait until it is processed and compare what it cost with the estimate. Mercado Pago of company 01 is a good one: 23 CSV files, 23 pages, ≈ €2.30.

```bash
python3 onboarding/scripts/connect.py --company 01 --source "Pagos - Mercado Pago" --upload
```

Like any upload, this waits until the team agrees to put data into Talonic. If Talonic bills differently, change the rule in `inventory.py` (`CHARS_PER_PAGE`, `msg_pages`) and rebuild the cards (*Regenerate*, below).

## Known gaps

- **Tested against Talonic twice, in a test workspace on the free tier, which charged nothing.** On 10 Dec 2026 `connect.py` uploaded the 13 files of 09's *UK / Archivos - OneDrive*, then the 25 files of the format sample; [the sample's results](results/sample-2026-12-10.md). Every kind of file went in and was recognised. Talonic counts a text, XML, CSV or XLSX file as about one page per 50,000 characters; the cards now count pages that way (see *Cost*). Still unknown: what Talonic bills, and how well it answers.
- **Not real connectors.** The test covers what Talonic does with a company's documents: reading, linking, answering. It does not test the connectors themselves (sign-in, sync, folder picking).
- **Permissions.** Uploaded documents are visible to the whole workspace, while a real mailbox is only visible to its owner. The permission questions (type `Permissions`) only make sense once you limit what a person sees, for example by assigning that person a collection; otherwise skip them.
- **Answers that rely on ground truth only.** Some answers name the ground truth (`_CONTROL/verdad/…`) as evidence. Talonic never sees those tables: the answer has to be built from the documents.
- **Sources taken from traps.** For a few questions of 02 and 07, the key names only a trap. The card then lists the sources described in that trap, or none.

## Regenerate

```bash
python3 onboarding/scripts/inventory.py        # documents, pages and rows per source -> inventory.json
python3 onboarding/scripts/build_manifest.py   # sources, costs, first questions     -> companies.json
python3 onboarding/scripts/build_cards.py      # the ten cards and the table above
```
