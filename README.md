# MERIDIAN | M&A and LBO Intelligence Engine

MERIDIAN is a Python, SQL and Streamlit analytics project for the announced Microsoft acquisition of Activision Blizzard and a separate, hypothetical sponsor-led LBO. It combines cutoff-controlled historical data, integrated forecasts, valuation, transaction analysis, debt paydown, return sensitivities and risk scenarios.

> **Transaction distinction:** Microsoft announced a strategic acquisition on January 18, 2022. That actual deal was not an LBO. MERIDIAN's sponsor financing, purchase accounting, synergies and investor returns are independent illustrative assumptions.

All monetary model outputs are USD millions unless labeled otherwise. Historical source observations retain URLs, publication dates, periods, currency and units. Missing actual deal inputs remain blank rather than being fabricated.

## Verified base case

The validated hypothetical LBO case produces **11.81% sponsor IRR** and **1.75x MOIC** over five years. Entry EV is $59,490mm; sponsor equity is $44,654.8mm; exit EV is $81,403.5mm; and exit equity proceeds are $78,043.5mm. The separate formula-linked Excel model was recalculated and ties to Python within floating-point precision. Sources and uses reconcile and forecast balance-sheet checks are zero.

These are outputs of editable model assumptions, not Microsoft deal terms, Activision Blizzard guidance or an investment recommendation. The original user's Excel workbook is not overwritten.

## Project contents

- `dashboard/app.py` - interactive dashboard with seven tabs for overview, sourced history, integrated statements, valuation and M&A, hypothetical LBO, risk and sensitivity, and exports.
- `src/meridian/` - SEC data helpers, source ingestion, SQLite access, historicals, forecasts, DCF/WACC, comps, deal/PPA/EPS, LBO, scenarios, Monte Carlo and validation.
- `financial_data/` - announcement-date facts, separate retrospective actuals, model assumptions, source inventory and comp/transaction inputs.
- `python_SQL/schema.sql` - normalized local SQLite schema.
- `tests/` - automated tests for cutoff handling, model mechanics and material financial checks.
- `docs/methodology.md`, `docs/sources.md`, `docs/validation_status.md` - methodology, source policy and actual validation results.
- `deliverables/` - reconciled formula-linked Excel model, seven-slide investment banking pitchbook and transaction research report. Other local workbook iterations are retained but are not needed to run the app.

## Financial methodology

Announcement-date analysis uses only information public on or before **January 18, 2022**. Activision Blizzard FY2020 revenue is $8,086mm; revenue TTM through September 30, 2021 is $9,052mm; issuer-reconciled TTM EBITDA is $3,305mm. FY2021 results published after the cutoff are kept in a separately labelled retrospective dataset.

The five-year forecast links income statement, cash flow and balance sheet schedules. The DCF values unlevered free cash flow using WACC and Gordon Growth terminal value. Comps calculate indicative EV multiples from January 14, 2022 prices and reported financials. M&A modules distinguish announced value, equity consideration and enterprise value; unsupported actual equity consideration, purchase accounting and financing inputs are not imputed. The hypothetical LBO funds minimum cash at close, models senior and junior debt, scheduled amortization and a senior-first cash sweep; equity proceeds then drive MOIC and IRR. Scenario, entry/exit sensitivity, break-even and seeded Monte Carlo analyses hold their editable assumptions visible.

See [Financial methodology](docs/methodology.md) and [Source register](docs/sources.md) for formulas and attribution.

## Data limitations

- The announcement-date comp set currently contains only **Electronic Arts and Take-Two**. Quarter-end basic shares and secondary historical share-price sources make their market capitalization and EV multiples approximate.
- The only included precedent is **Take-Two / Zynga**, announced January 10, 2022. The announced EV is approximately $12.7bn; target LTM denominators and multiples are reconstructed and indicative.
- No additional observations are included without a fully traceable pre-cutoff price, shares, net debt and consistent LTM financial denominator. These limited samples are not robust statistical valuation ranges.
- Exact actual equity consideration, standalone EV, closing sources and uses and actual purchase price allocation are unavailable from the included announcement-date inputs. The $68.7bn announced value includes target net cash and is not relabeled as standalone EV.
- Forecast, WACC, synergy, PPA and sponsor financing inputs are editable assumptions, not management guidance. The standalone forecast also simplifies non-current productive assets and existing funded debt; see methodology.

## Installation and local use

Requires Python 3.12 (tested with Python 3.12.10) and a supported Windows, macOS or Linux environment.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -q
python -m streamlit run dashboard\app.py
```

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -q
python -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). Run commands from the repository root. The app initializes its local SQLite store from the checked-in source data. Dashboard exports are written to `financial_data/exports/` and excluded from Git.

## GitHub Actions

`.github/workflows/tests.yml` installs the declared requirements on Python 3.12 and runs the pytest suite for pushes and pull requests. The workflow uses no credentials or external data services.

## Streamlit Community Cloud deployment

1. Add this project to a GitHub repository using GitHub Desktop (see below).
2. In Streamlit Community Cloud, create an app from that repository and select `dashboard/app.py` as the entrypoint.
3. Select Python 3.12 if the deployment settings offer a runtime choice. Streamlit installs packages from the root `requirements.txt`.
4. No application secrets are required. Do not add local `.env` or `.streamlit/secrets.toml` files to Git.

The app reads its inputs using paths relative to its own source file, so the entrypoint can run from the repository root in a clean deployment. The local SQLite database is regenerated from source CSV files at app startup.

## Publish with GitHub Desktop

1. Open GitHub Desktop and choose **File → Add Local Repository**, then select the MERIDIAN project folder.
2. If GitHub Desktop says the folder is not a Git repository, choose **Create a Repository** for this existing project folder. Keep the existing files and use the included `.gitignore`.
3. Review the changes list. Confirm `.venv`, caches, SQLite, exports and secrets are absent; retain the final reconciled workbook, pitchbook and report under `deliverables/`.
4. Commit the project and publish to the intended GitHub account/repository. Choose public or private visibility deliberately; publication is not performed by this project.

## Validation

Latest validation: **11 pytest tests passed**, including a dashboard AppTest. A clean Python 3.12 environment installed the declared requirements and rendered all seven tabs with zero app exceptions. The reconciled workbook's key LBO outputs tie to Python. Detailed evidence and remaining visual-review limitations are recorded in [validation status](docs/validation_status.md).
