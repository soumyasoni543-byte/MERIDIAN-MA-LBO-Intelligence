# Validation status (December 4, 2026)

## Environment and automated tests

- MERIDIAN virtual environment recreated from the verified Python 3.12.10 interpreter. The project requirements install and all required libraries import successfully.
- Full test suite: **11 passed** (`python -m pytest -q`, 25.24 seconds), including a dashboard AppTest that asserts all seven tabs, primary charts, assumptions and export/action controls render without exceptions.
- Financial tests cover source cutoff controls, statement reconciliation, DCF/valuation, purchase accounting and EPS bridge, LBO sources and uses, debt repayment priority, sensitivity behavior, and reproducible Monte Carlo output.
- A clean Python 3.12 environment installed `requirements.txt`; the 10 then-existing financial tests passed and AppTest rendered all seven tabs and three charts with zero exceptions. The dashboard smoke test is now included in the 11-test suite.

## Dashboard smoke test

- Streamlit `AppTest` completed with **0 app exceptions**.
- Seven tabs rendered: Overview; Historical & sources; Integrated 3-Statement; Valuation & M&A; Hypothetical LBO; Risk & sensitivity; Exports.
- Default app showed 3 Plotly charts, 7 sliders, 9 metric blocks and 9 dataframes. Monte Carlo and export controls are present. Prior interactive smoke checks successfully changed an assumption, ran Monte Carlo and wrote the CSV and XLSX exports.
- Live Streamlit health endpoint returned `ok` at `http://localhost:64239` during validation.
- Deprecated `use_container_width` arguments were replaced with the supported `width="stretch"` API. The deprecation scan is clear and the updated dashboard smoke test passes.

## Excel and Python reconciliation

- The original user-supplied `MERIDIAN_MA_LBO_Model.xlsx` was preserved and not used as an output target.
- The separate reconciled model `deliverables/MERIDIAN_Formula_Linked_Model_Reconciled.xlsx` was recalculated in Microsoft Excel. Its base case ties to the Python model within floating-point precision.
- Base LBO: entry EV $59,490.0mm; sponsor equity $44,654.8mm; exit EV $81,403.5mm; exit debt $4,839.9mm; exit cash $1,479.9mm; exit equity proceeds $78,043.5mm; MOIC 1.7477x; IRR 11.8134%.
- Sources-and-uses check is below $0.01mm; projected balance sheet checks are zero; no unintended Excel formula errors were observed.
- Python senior debt repayment logic was corrected so junior debt does not repay while term debt remains outstanding. A regression test covers this priority.

## Original versus updated LBO output

The original workbook's 12.70% IRR / 1.82x MOIC and the current Python / reconciled workbook's 11.81% / 1.75x are not competing calculations under the same assumptions. The original case uses 15.0x entry and exit multiples, one 6.5% debt tranche, 100% cash sweep, different EBITDA/operating forecasts and cash treatment. The updated case uses 18.0x entry / 16.0x exit, 5.0x leverage split between 7.0% senior and 10.0% junior debt, 1.0% amortization, 75% cash sweep, and the issuer-reconciled Q3 2021 TTM EBITDA base. The updated entry equity check is $44,654.8mm versus $35,130.2mm in the original workbook, a $9,524.6mm increase; exit equity proceeds increase by approximately $14,172.6mm, but the entry investment and operating/debt assumptions also change. An apples-to-apples assumption bridge is not embedded in the existing original workbook.

## Data and model limitations

- Current announcement-date trading comps contain EA and Take-Two, and the precedent set contains Take-Two / Zynga. These are the observations currently supported by the included source files. No further valuation observations were added without a fully traceable pre-cutoff price, shares, net debt and consistent LTM denominator. The peer set therefore remains narrower than the requested five names and the precedent set narrower than three transactions.
- Peer market capitalization uses quarter-end basic shares and historical closing prices, not fully diluted shares. Enterprise values and multiples are indicative. Zynga's announced enterprise value is stated by Take-Two as approximately $12.7bn; the dataset does not imply an unsupported equity value or net debt split.
- Hypothetical forecasts, purchase price allocation inputs, synergies, debt sizing and sponsor terms are editable modelling assumptions, not company guidance or the actual Microsoft acquisition financing.
- The workbook contains intentional unavailable outputs where actual transaction inputs are not sourced. Those should not be read as zero-valued economics.

## Deliverables, source control and deployment

- The reconciled formula-linked workbook, seven-slide pitchbook and transaction research report are maintained as separate deliverables. Other workbook versions and review artifacts were preserved; the original workbook was not overwritten.
- Personal `lastModifiedBy` metadata was removed from the final reconciled workbook. All other workbook package entries, including formulas and cached values, were preserved byte-for-byte during this metadata-only cleanup.
- The pitchbook has seven slides and the Word report opens as a valid OOXML package, but rendered visual review of the workbook, pitchbook and report could not be completed: Office COM could calculate the Excel model, while PowerPoint COM failed to start in this non-interactive session (`80070520`, logon session unavailable). No visual inspection of these deliverables is claimed.
- `.gitignore` excludes virtual environments, secrets, caches, the local SQLite database, exports, logs and intermediate workbook iterations while retaining the final reconciled workbook, pitchbook and report. Repository-wide text search found no personal Windows paths or obvious credential patterns in publishable source files; final workbook metadata was scrubbed of the personal editor name.
- Git is installed, but the workspace has no initialized `.git` repository or remote. GitHub CLI and credentials are unavailable, and no destination repository was specified. Publication therefore remains blocked pending an authenticated GitHub connection and the target repository URL; no push was attempted.
- Streamlit Community Cloud deployment is prepared by the documented `dashboard/app.py` entrypoint and `requirements.txt`, but requires an authenticated hosted repository and user-selected app/repository.
- GitHub Actions is configured in `.github/workflows/tests.yml` to install requirements on Python 3.12 and run pytest for pushes and pull requests.
