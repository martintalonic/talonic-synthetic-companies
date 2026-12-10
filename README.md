# Talonic: synthetic companies

Ten fictional companies built to test [Talonic](https://talonic.com). Each one comes with the exports and documents of its systems (`DATOS`), the ground truth of what really happened (`_CONTROL/verdad`), and traps and questions with exact answers. Every company, person and figure here is invented.

**Project dashboard:** https://claude.ai/artifact/PpebvXWSJnwJcGGEsLqB5x (what each company has, which systems the data comes from, and example documents).

## The companies

Each company folder has a README with a short description and its **sources**: one folder per system, with a link, the number of files and the Talonic connector it stands in for.

| | Company | Country | Business | Employees | Documents |
|---|---|---|---|---:|---:|
| 01 | [Brote Sur Comunicación S.R.L.](EMPRESAS/01%20Brote%20Sur%20Comunicacion%20-%20Argentina) | Argentina | Communications agency, Buenos Aires | 15 | 4,194 |
| 02 | [Kleinert & Vogt Präzisionsteile GmbH](EMPRESAS/02%20Kleinert%20Vogt%20Praezisionsteile%20-%20Alemania) | Germany | Precision parts manufacturer, Reutlingen | 250 | 2,388 |
| 03 | [Tulpwerk Software B.V.](EMPRESAS/03%20Tulpwerk%20Software%20-%20Paises%20Bajos) | Netherlands | B2B planning SaaS, Utrecht | 120 | 2,584 |
| 04 | [Delorme & Vasseur Conseil](EMPRESAS/04%20Delorme%20Vasseur%20Conseil%20-%20Francia) | France | Management consultancy, Lyon | 60 | 1,063 |
| 05 | [Wisłotrans Logistyka Sp. z o.o.](EMPRESAS/05%20Wislotrans%20Logistyka%20-%20Polonia) | Poland | Road freight & logistics, Poznań | 300 | 2,308 |
| 06 | [Construtora Serra do Ipê Ltda.](EMPRESAS/06%20Construtora%20Serra%20do%20Ipe%20-%20Brasil) | Brazil | Construction & installations, Belo Horizonte | 150 | 1,691 |
| 07 | [Medivalle Forniture Medicali S.r.l.](EMPRESAS/07%20Medivalle%20Forniture%20Medicali%20-%20Italia) | Italy | Medical device distributor, Bologna | 90 | 1,839 |
| 08 | [Calderbrook Lettings & Estates Ltd](EMPRESAS/08%20Calderbrook%20Lettings%20and%20Estates%20-%20Reino%20Unido) | United Kingdom | Lettings & property management, Leeds | 40 | 1,565 |
| 09 | [Lindqvist Nordic Group AB](EMPRESAS/09%20Lindqvist%20Nordic%20Group%20-%20Suecia) | Sweden, with subsidiaries in Germany, Spain and the UK | Industrial distribution group, Gothenburg | 600 | 1,524 |
| 10 | [Almacenes Garbí Distribución S.L.](EMPRESAS/10%20Almacenes%20Garbi%20Distribucion%20-%20Espana) | Spain | Online homeware wholesaler, Sabadell | 50 | 2,904 |
| | **Total** | | | | **22,060** |

## Testing Talonic with a company

The **[onboarding kit](onboarding/README.md)** turns each company into a test customer: sign up as one of its people, connect "your" mailbox, drive and ERP, and ask the agent questions whose exact answers are known. Everything is fictional, so nothing real is created: a script stands in for the connectors.

- **One card per company** (`onboarding/NN-<name>.md`): who signs up, the sources and what ingesting them costs, the questions to start with, and the test questions with their expected answers, in English (232 in all).
- **[`connect.py`](onboarding/scripts/connect.py)** connects a company: each folder of its export becomes a source in its Talonic workspace, and the files are uploaded into it through Talonic's API. For now it only shows the plan and the cost: nothing is uploaded until the team agrees.
- **Cost before connecting:** ingesting everything would be about 53,400 pages (≈ €5,340, counted the way Talonic counts them), so each card names the cheapest questions to start with, most of them under €50.
- **[`CLAUDE.md`](CLAUDE.md)** lets Claude Code do the setup and run the questions through Talonic's MCP.

The repository is public, so tools and agents can read it directly (for example through GitHub's MCP server).

## How to navigate it

- `EMPRESAS/NN Name - Country/DATOS/`: the documents as each system exports them (emails, invoices, scanned PDFs, ERP exports…), one folder per system.
- `EMPRESAS/NN Name - Country/_CONTROL/ficha.md`: who the company is and what is in its folders.
- `EMPRESAS/NN Name - Country/_CONTROL/verdad/`: what really happened, as CSV tables (the README in that folder explains each table).
- `EMPRESAS/NN Name - Country/_CONTROL/trampas_*.md` and `preguntas_y_respuestas.md`: the errors hidden in the data and the exact answers (in Spanish).

## How it was built

- `PLAYBOOK.md`: the rules shared by every company.
- `briefs/NN.md`: what is specific to each company.
- One session per company, each on its own `empresa-NN` branch, all merged into `main`. Each session only touched its own folder, its generators and `talonic-dashboard/trees/NN.py`, so the branches merged without conflicts.

## Structure

```
onboarding/                  onboarding kit: one card per company, test cases (JSON), manifest, loading scripts
EMPRESAS/
  NN Name - Country/         README.md, DATOS (documents) and _CONTROL (truth, traps and answers)
  _COMUN/generadores/        verdad_NN_*.py, datos_NN_*.py, dNN/ packages, comun.py, docs.py
  _COMUN/                    org charts of the ten companies
talonic-dashboard/           project dashboard; trees/NN.py defines each company's folder tree
```

## Regenerate

```bash
pip install -r requirements.txt
python3 EMPRESAS/_COMUN/generadores/verdad_01_brote_sur.py
python3 EMPRESAS/_COMUN/generadores/datos_01_brote_sur.py --clean
# same for 02-10: verdad_NN_<slug>.py and datos_NN_<slug>.py --clean
python3 talonic-dashboard/_build_archivos.py
```

Everything is deterministic: two runs give exactly the same files.
