"""Five-year integrated target-company statements with an explicit liquidity plug.

All values are USD millions. Opening actuals are sourced Q3 2021 values; operating
and financing drivers are user assumptions. The model forecasts stand-alone ATVI,
not the Microsoft combination and not the sponsor LBO.
"""
import pandas as pd

OPENING = {
    "cash": 9718.0, "receivables": 585.0, "software_current": 227.0,
    "other_current_assets": 681.0, "software_noncurrent": 349.0,
    "ppe": 171.0, "deferred_tax_assets": 1400.0, "other_assets": 632.0,
    "intangibles": 449.0, "goodwill": 9765.0, "accounts_payable": 248.0,
    "deferred_revenue": 844.0, "accrued_liabilities": 924.0, "debt": 3607.0,
    "deferred_tax_liabilities": 433.0, "other_liabilities": 971.0, "equity": 16950.0,
}

def project_three_statements(base_revenue, assumptions, opening=None, years=5):
    """Project linked IS/BS/CF; revolver draw keeps minimum cash where capacity allows."""
    b = dict(OPENING if opening is None else opening)
    rev = float(base_revenue)
    tax_rate = float(assumptions["tax_rate"])
    growth = float(assumptions["revenue_growth"])
    margin = float(assumptions["ebitda_margin"])
    da_pct = float(assumptions["da_pct_revenue"])
    capex_pct = float(assumptions["capex_pct_revenue"])
    min_cash = float(assumptions.get("minimum_cash", 500.0))
    revolver_limit = float(assumptions.get("revolver_limit", 2000.0))
    revolver_rate = float(assumptions.get("revolver_interest_rate", .09))
    term_rate = float(assumptions.get("term_loan_interest_rate", .07))
    nwc_keys = ("receivables", "software_current", "other_current_assets", "accounts_payable", "deferred_revenue", "accrued_liabilities")
    def nwc(bs): return bs["receivables"]+bs["software_current"]+bs["other_current_assets"]-bs["accounts_payable"]-bs["deferred_revenue"]-bs["accrued_liabilities"]
    prev_nwc = nwc(b)
    revolver = 0.0
    rows = []
    for year in range(1, years+1):
        revenue = rev*(1+growth)
        ebitda = revenue*margin
        da = revenue*da_pct
        ebit = ebitda-da
        capex = revenue*capex_pct
        # Working capital accounts scale with revenue. Accounts payable and accruals
        # are modeled separately to make the cash-flow bridge auditable.
        next_bs = dict(b)
        for k in ("receivables", "software_current", "other_current_assets", "accounts_payable", "deferred_revenue", "accrued_liabilities"):
            next_bs[k] = b[k]*(revenue/rev)
        delta_nwc = nwc(next_bs)-prev_nwc
        productive_open = b["software_noncurrent"]+b["ppe"]+b["intangibles"]
        productive_close = max(0.0, productive_open+capex-da)
        # Hold productive assets in a single combined operating asset line to avoid
        # inventing a split between software capitalization, PP&E, and amortization.
        next_bs["software_noncurrent"] = productive_close
        next_bs["ppe"] = 0.0
        next_bs["intangibles"] = 0.0
        # Average-balance interest is solved by iteration because revolver usage is
        # determined by cash flow after interest.
        opening_cash, opening_rev = b["cash"], revolver
        interest = (b["debt"]+opening_rev)*term_rate
        ending_rev = opening_rev
        for _ in range(50):
            pretax = ebit-interest
            taxes = max(0.0, pretax*tax_rate)
            ni = pretax-taxes
            cfo = ni+da-delta_nwc
            cfi = -capex
            pre_finance_cash = opening_cash+cfo+cfi
            # Preserve minimum operating cash. Deficits draw the revolver; surplus
            # repays it first. Excess cash above the floor is retained.
            required_rev = max(0.0, min(revolver_limit, opening_rev+min_cash-pre_finance_cash))
            if pre_finance_cash > min_cash and opening_rev > 0:
                required_rev = max(0.0, opening_rev-(pre_finance_cash-min_cash))
            new_interest = b["debt"]*term_rate
            new_interest += (opening_rev+required_rev)/2*revolver_rate
            if abs(new_interest-interest)<1e-8 and abs(required_rev-ending_rev)<1e-8:
                interest, ending_rev = new_interest, required_rev
                break
            interest, ending_rev = new_interest, required_rev
        pretax = ebit-interest
        taxes = max(0.0, pretax*tax_rate)
        ni = pretax-taxes
        cfo = ni+da-delta_nwc
        cfi = -capex
        revolver_change = ending_rev-opening_rev
        cff = revolver_change
        ending_cash = opening_cash+cfo+cfi+cff
        next_bs["cash"] = ending_cash
        next_bs["debt"] = b["debt"]
        next_bs["equity"] = b["equity"]+ni
        assets = sum(next_bs[k] for k in ("cash","receivables","software_current","other_current_assets","software_noncurrent","ppe","deferred_tax_assets","other_assets","intangibles","goodwill"))
        liabilities = sum(next_bs[k] for k in ("accounts_payable","deferred_revenue","accrued_liabilities","debt","deferred_tax_liabilities","other_liabilities"))+ending_rev
        equity = next_bs["equity"]
        rows.append({"year":year,"revenue":revenue,"growth":growth,"ebitda":ebitda,"ebitda_margin":margin,
            "da":da,"ebit":ebit,"interest":interest,"pretax_income":pretax,"taxes":taxes,"net_income":ni,
            "cfo":cfo,"capex":capex,"cfi":cfi,"revolver_change":revolver_change,"cff":cff,
            "cash":ending_cash,"revolver":ending_rev,"assets":assets,"liabilities":liabilities,"equity":equity,
            "balance_check":assets-liabilities-equity,"nwc":nwc(next_bs),"change_nwc":delta_nwc,
            "funding_shortfall":max(0.0,min_cash-ending_cash)})
        b, rev, revolver, prev_nwc = next_bs, revenue, ending_rev, nwc(next_bs)
    return pd.DataFrame(rows)

