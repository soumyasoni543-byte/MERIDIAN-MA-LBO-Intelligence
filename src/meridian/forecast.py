import pandas as pd

def integrated_forecast(base_revenue, assumptions, years=5, base_ebitda_margin=None):
    """Transparent operating forecast. Assumptions are explicitly hypothetical."""
    growth = assumptions["revenue_growth"]
    margin = base_ebitda_margin if base_ebitda_margin is not None else assumptions["ebitda_margin"]
    da_pct, capex_pct, nwc_pct = (assumptions[k] for k in ("da_pct_revenue", "capex_pct_revenue", "nwc_pct_revenue"))
    rows, prev = [], float(base_revenue)
    prev_nwc = prev * nwc_pct
    for year in range(1, years + 1):
        revenue = prev * (1 + growth)
        ebitda = revenue * margin
        da = revenue * da_pct
        ebit = ebitda - da
        capex = revenue * capex_pct
        nwc = revenue * nwc_pct
        rows.append({"year": year, "revenue": revenue, "growth": growth, "ebitda": ebitda,
                     "ebitda_margin": ebitda / revenue, "da": da, "ebit": ebit,
                     "capex": capex, "nwc": nwc, "change_nwc": nwc-prev_nwc,
                     "ufcf": ebit*(1-assumptions["tax_rate"]) + da-capex-(nwc-prev_nwc)})
        prev, prev_nwc = revenue, nwc
    return pd.DataFrame(rows)
