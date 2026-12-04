import numpy as np
import pandas as pd

def wacc(risk_free, beta, erp, cost_of_debt, tax_rate, equity_value, debt_value):
    total = equity_value + debt_value
    if not np.isfinite([risk_free,beta,erp,cost_of_debt,tax_rate,equity_value,debt_value]).all():
        raise ValueError("WACC inputs must be finite")
    if total <= 0 or equity_value < 0 or debt_value < 0: raise ValueError("Capitalization weights must be non-negative and total positive")
    return equity_value/total*(risk_free+beta*erp) + debt_value/total*cost_of_debt*(1-tax_rate)

def dcf(forecast: pd.DataFrame, discount_rate, terminal_growth):
    if not np.isfinite([discount_rate,terminal_growth]).all() or not np.isfinite(forecast.ufcf.to_numpy(dtype=float)).all():
        raise ValueError("DCF inputs and forecast cash flows must be finite")
    if discount_rate <= terminal_growth: raise ValueError("WACC must exceed terminal growth")
    flows = forecast.ufcf.to_numpy(dtype=float)
    periods = np.arange(1, len(flows)+1)
    pv_flows = flows/(1+discount_rate)**periods
    terminal = flows[-1]*(1+terminal_growth)/(discount_rate-terminal_growth)
    pv_terminal = terminal/(1+discount_rate)**len(flows)
    return {"enterprise_value": float(pv_flows.sum()+pv_terminal), "pv_forecast": float(pv_flows.sum()),
            "terminal_value": float(terminal), "pv_terminal": float(pv_terminal),
            "terminal_value_pct_ev": float(pv_terminal/(pv_flows.sum()+pv_terminal))}

def multiple_summary(observations: pd.DataFrame, multiple="ev_ebitda"):
    vals = pd.to_numeric(observations[multiple], errors="coerce").dropna()
    if vals.empty: return {"count": 0, "median": np.nan, "q1": np.nan, "q3": np.nan}
    return {"count": len(vals), "median": float(vals.median()), "q1": float(vals.quantile(.25)), "q3": float(vals.quantile(.75))}

def implied_valuation(denominator, multiple):
    return float(denominator * multiple)
