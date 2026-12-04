def actual_deal_terms():
    """Reported terms only; unknown consideration bridge components stay None."""
    return {"buyer": "Microsoft", "target": "Activision Blizzard", "announcement_date": "2022-01-18",
            "price_per_share_usd": 95.0, "cash_consideration": True,
            "announced_value_usd_bn_inclusive_net_cash": 68.7,
            "equity_purchase_consideration_usd_bn": None, "standalone_enterprise_value_usd_bn": None,
            "classification": "Actual strategic acquisition announcement; not an LBO",
            "source_url": "https://investor.activision.com/news-releases/news-release-details/microsoft-acquire-activision-blizzard-bring-joy-and-community/"}

def equity_consideration(shares_diluted_m, price_per_share):
    return float(shares_diluted_m * price_per_share)

def purchase_price_allocation(consideration, identifiable_assets_fv, liabilities_fv, nci=0.0, previously_held_interest=0.0):
    net_assets = identifiable_assets_fv - liabilities_fv
    goodwill = consideration + nci + previously_held_interest - net_assets
    return {"net_identifiable_assets": net_assets, "goodwill": goodwill}

def synergy_schedule(revenue_synergy, cost_synergy, realization, tax_rate, years=5, revenue_contribution_margin=0.35):
    rows=[]
    for y, pct in enumerate(realization, start=1):
        rs, cs = revenue_synergy*pct, cost_synergy*pct
        contribution=rs*revenue_contribution_margin
        rows.append({"year":y,"revenue_synergy":rs,"revenue_synergy_contribution":contribution,
                     "cost_synergy":cs,"pretax_synergy":contribution+cs,
                     "after_tax_synergy":(contribution+cs)*(1-tax_rate)})
    return rows

def pro_forma_eps(target_net_income, buyer_net_income, shares_buyer_m, shares_issued_m=0, after_tax_synergies=0, financing_cost=0, amortization=0):
    standalone = buyer_net_income / shares_buyer_m
    proforma = (buyer_net_income+target_net_income+after_tax_synergies-financing_cost-amortization)/(shares_buyer_m+shares_issued_m)
    return {"buyer_eps":standalone,"pro_forma_eps":proforma,"eps_change":proforma-standalone,
            "accretion_dilution_pct":proforma/standalone-1}

def sources_uses(purchase_equity, debt_refinanced, fees, debt_sources, sponsor_equity=None):
    uses = purchase_equity+debt_refinanced+fees
    equity = uses-debt_sources if sponsor_equity is None else sponsor_equity
    return {"uses": uses, "debt_sources": debt_sources, "sponsor_equity": equity,
            "sources": debt_sources+equity, "check": debt_sources+equity-uses}
