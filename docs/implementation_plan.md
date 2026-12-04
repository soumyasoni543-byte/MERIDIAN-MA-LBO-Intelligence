# Implementation plan and architecture

## Delivered components

1. Source inventory and cutoff-safe/retrospective datasets for the January 18, 2022 announcement analysis.
2. SQLite schema and source-aware ingestion layer.
3. Historical statement facts, five-year stand-alone integrated income statement / cash flow / balance sheet forecast, DCF/WACC, trading comps and a precedent transaction.
4. Actual Microsoft announcement terms, hypothetical purchase accounting, synergy and EPS modules, and a separate hypothetical sponsor LBO.
5. Bear/base/bull cases, entry/exit sensitivity, break-even exit multiple and seeded Monte Carlo module.
6. Seven-tab Streamlit interface with Plotly charts and CSV/XLSX exports.
7. Formula-linked Office model, research report and pitchbook in `deliverables/`.
8. Financial validation functions and pytest tests. An earlier five-test version passed; the expanded suite still requires rerunning after the isolated base Python environment is restored.

## Architecture

`src/meridian/` contains calculation and data modules. CSV files preserve source metadata and separate post-cutoff actuals. `database.py` persists facts and model runs in SQLite. `dashboard/app.py` is the presentation layer. `scripts/generate_deliverables.mjs` generates separate Office Open XML artifacts without writing to the manually maintained workbook.

## Controls and open verification

- Actual Microsoft deal terms are labeled as a strategic acquisition, not an LBO. The sponsor LBO is hypothetical.
- Announcement-date sources are restricted through 2022-01-18. Later target actuals remain retrospective.
- Unknown actual equity consideration, standalone enterprise value, closing financing and PPA components remain blank.
- Operating, valuation, debt and synergy assumptions are editable and labeled.
- Source and valuation calculations are documented in `methodology.md` and `sources.md`.
- Generated Office packages and XML were validated locally. Rendering in Excel/PowerPoint/Word was not performed in this session.
- Live Python tests and Streamlit smoke tests are pending because the venv launcher cannot access its configured base Python 3.12 installation.
