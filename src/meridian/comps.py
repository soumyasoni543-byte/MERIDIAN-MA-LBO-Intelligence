"""Source-aware public trading comps and precedent transaction calculations."""
import numpy as np
import pandas as pd

def trading_comps(rows: pd.DataFrame) -> pd.DataFrame:
    out=rows.copy()
    out["market_cap_mm"]=out["share_price_usd"]*out["shares_outstanding_m"]
    out["net_debt_mm"]=out["debt_mm"]-out["cash_mm"]-out.get("short_term_investments_mm",0)
    out["enterprise_value_mm"]=out["market_cap_mm"]+out["net_debt_mm"]
    out["ev_revenue"]=out["enterprise_value_mm"]/out["revenue_ltm_mm"]
    out["ev_ebitda"]=out["enterprise_value_mm"]/out["ebitda_ltm_mm"]
    out.loc[out["ebitda_ltm_mm"]<=0,["ev_ebitda"]]=np.nan
    out["data_as_of"]=out["market_price_date"].astype(str)
    return out

def comp_summary(rows: pd.DataFrame, multiple="ev_ebitda"):
    vals=pd.to_numeric(rows[multiple],errors="coerce").dropna()
    return {"n":int(vals.count()),"low":float(vals.min()) if len(vals) else np.nan,
        "median":float(vals.median()) if len(vals) else np.nan,"high":float(vals.max()) if len(vals) else np.nan}

def precedent_analysis(rows: pd.DataFrame) -> pd.DataFrame:
    out=rows.copy()
    ev_col="announced_ev_mm" if "announced_ev_mm" in out else "enterprise_value_mm"
    rev_col="target_ltm_revenue_mm" if "target_ltm_revenue_mm" in out else "revenue_ltm_mm"
    ebitda_col="target_ltm_ebitda_mm" if "target_ltm_ebitda_mm" in out else "ebitda_ltm_mm"
    out["calculated_ev_mm"]=out[ev_col]
    out["ev_revenue"]=out["calculated_ev_mm"]/out[rev_col]
    out["ev_ebitda"]=out["calculated_ev_mm"]/out[ebitda_col]
    out.loc[out[ebitda_col]<=0,["ev_ebitda"]]=np.nan
    return out
