# Source register and cutoff policy

The full inventory, source URLs, publication/filing dates, reporting periods, currencies and units are in `financial_data/source_inventory.csv`. Target historical financial facts map to source IDs in `financial_data/announcement_historical.csv`. The company facts API helper retains filing dates and excludes observations filed after the cutoff.

## Announcement-date eligible sources

| Source | Date | Use |
|---|---:|---|
| Activision Blizzard 2020 Form 10-K (SEC) | 2021-02-26 | FY2018-FY2020 historical revenue and operating income |
| Activision Blizzard Q3 2021 Form 10-Q (SEC) | 2021-11-02 | Q3/9M2021 and balance-sheet inputs |
| Activision Blizzard Q3 2021 earnings release (IR) | 2021-11-02 | Issuer-reconciled TTM EBITDA |
| Electronic Arts Q2 FY2022 Form 10-Q (SEC) | 2021-11-09 | Peer shares, balance sheet, GAAP income statement and D&A |
| Take-Two Q2 FY2022 Form 10-Q (SEC) | 2021-11-04 | Peer shares, balance sheet, GAAP income statement and D&A |
| Zynga Q3 2021 Form 10-Q (SEC) | 2021-11-09 | Precedent target financials |
| EA and Take-Two historical price pages | 2022-01-14 | Third-party close prices, $130.44 and $152.58 respectively |
| Take-Two / Zynga merger announcement | 2022-01-10 | Approximate $12.7bn announced EV and transaction terms |
| Microsoft / Activision Blizzard announcement | 2022-01-18 | Actual $95 cash offer per share and $68.7bn value inclusive of target net cash |

## Retrospective-only sources

Activision Blizzard FY2021 results were published February 3, 2022. Its 2021 Form 10-K was filed February 25, 2022, and the definitive merger proxy was filed March 21, 2022. They are retained only in `financial_data/retrospective_actuals.csv` or the source inventory for explicitly retrospective analysis. They are not eligible in announcement-date valuation, forecasts, comps, LBO or risk outputs.

## Data limitations and traceability

EA and Take-Two market prices are from FinanceCharts, not primary exchange data; accounting inputs are from issuer SEC filings. Quarter-end shares outstanding are basic shares and yield approximate market capitalization. Historical LTM periods are reconstructed from audited/reported annual and interim values. EBITDA is derived as GAAP operating income plus D&A for peers and precedent target. Zynga's announced EV is approximate; its equity value and net debt are not populated separately. The precedent denominator and EV multiple are therefore indicative.

Source URLs are preserved on each row. Empty fields mean unavailable or not split by source. Do not infer exact actual Microsoft equity consideration, standalone EV, closing sources and uses, or actual purchase price allocation from the headline transaction value. The headline value includes target net cash and is not labeled standalone EV.
