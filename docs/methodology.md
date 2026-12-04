# Financial methodology

All model monetary values are USD millions unless labeled otherwise. Share price is USD per share. Reporting periods, publication dates and source URLs are retained on source data. The analysis cutoff is January 18, 2022. Post-cutoff issuer results stay in a separate retrospective dataset.

## Historical statements and integrated forecast

Activision Blizzard FY2020 revenue was $8,086mm. TTM revenue to September 30, 2021 is FY2020 + 9M2021 - 9M2020 = $9,052mm. The issuer-reconciled TTM EBITDA is $3,305mm. TTM EBITDA is not estimated from an assumed margin. All historical figures are reported GAAP unless specifically identified as issuer-calculated EBITDA.

The stand-alone integrated forecast opens with the actual September 30, 2021 balance sheet. Forecast revenue growth, margins, D&A, capex, tax, minimum cash and liquidity are assumptions. Current operating assets and liabilities scale with revenue. Reported non-current software development, PP&E and acquired intangible balances roll together as a combined productive-asset pool by capex less D&A to avoid inventing category-level splits. Existing funded debt is held constant in this stand-alone forecast. Net income feeds retained earnings; D&A and working capital feed CFO; capex feeds CFI; and a revolver liquidity plug feeds CFF. Interest includes an average-balance revolver component. Annual balance-sheet checks and any revolver-capacity shortfall are reported. This is a transparent modeling simplification, not issuer guidance.

The illustrative DCF uses UFCF = EBIT - cash taxes + D&A - capex - change in NWC. Enterprise value is the present value of forecast UFCF plus terminal value. Terminal value = final-year UFCF x (1 + g) / (WACC - g). WACC = E/(D+E) x cost of equity + D/(D+E) x after-tax cost of debt. Cost of equity = risk-free rate + beta x equity risk premium. Inputs without a source are editable assumptions. WACC must exceed terminal growth.

## Trading comps and precedent transactions

Peer equity value is the January 14, 2022 close multiplied by quarter-end shares outstanding, not a fully diluted share count. EV adds reported debt and deducts cash and short-term investments. Peer LTM financials equal the last reported fiscal year plus current YTD less prior-year comparable YTD. EBITDA is derived from GAAP operating income plus reported D&A. The two observations are EA and Take-Two. Market prices come from third-party historical price pages; SEC filings support accounting inputs. Peer EVs and multiples are approximate, not fully diluted market capitalization calculations.

The Take-Two / Zynga transaction is the single sourced precedent announced January 10, 2022. Its approximate $12.7bn announced EV divided by reconstructed Zynga LTM revenue and EBITDA gives indicative multiples. The EBITDA denominator is derived from GAAP operating income plus D&A. Zynga's high growth and mobile mix make this a weak direct comparable. Microsoft / Activision is not used as a precedent.

## Actual transaction and purchase accounting

Microsoft announced a $95 cash offer per Activision Blizzard share and stated an announced transaction value of $68.7bn inclusive of target net cash. These are distinct reported measures. Exact equity consideration, standalone EV and sources and uses are not calculated without an appropriately sourced fully diluted share count and balance-sheet bridge. The actual deal is a strategic acquisition, not an LBO. Purchase price allocation is an illustrative hypothetical module; goodwill = consideration transferred + NCI + fair value of any previously held interest - fair value of identifiable net assets. Missing actual PPA inputs remain unknown.

## Hypothetical LBO

The sponsor case is illustrative and independent of Microsoft's actual transaction. Entry uses include enterprise value, transaction fees and minimum cash funded at close. Sources include senior term debt, junior debt and sponsor equity. Minimum cash is a funded operating asset retained at the cash floor. Interest uses beginning-of-year debt, scheduled senior amortization is applied, and the cash sweep pays senior debt before junior debt. Unswept cash is retained. The simplified LBO does not include revolver financing, interim sponsor distributions or management incentive equity. Exit equity = exit EV - remaining debt + cash. MOIC = exit equity / sponsor equity; IRR = MOIC^(1/holding years) - 1.

## Risk, scenarios and checks

Bull, base and bear cases change explicitly named inputs. Monte Carlo draws are reproducible with a recorded seed and are analytical illustrations, not forecasts. Sensitivity tables recalculate IRR across entry and exit multiples while holding other inputs fixed. Break-even exit multiple uses a bounded numerical solver and returns a value only when the target IRR is bracketed.

Automated checks cover source cutoff, sources and uses, debt roll-forward, cash waterfall, DCF discounting, statement balance, comp inputs, and IRR/MOIC identity. Integrated balance-sheet differences below $1mm are treated as source-rounding tolerance because opening reported USD-million balances are rounded. Unavailable data is a limitation, never a plug to invent.
