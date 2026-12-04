import pandas as pd

def check_sources_uses(result, tolerance=1e-6):
    return abs(float(result["check"])) <= tolerance

def check_debt_rollforward(schedule: pd.DataFrame, tolerance=1e-6):
    if schedule.empty: return False
    for _, r in schedule.iterrows():
        if abs(r.term_begin-r.term_amortization-r.term_sweep-r.term_end)>tolerance: return False
        if abs(r.junior_begin-r.junior_repayment-r.junior_end)>tolerance: return False
        if min(r.term_end,r.junior_end,r.cash_available,r.cash)<-tolerance: return False
    return True

def check_dcf(result):
    return result["enterprise_value"] >= result["pv_forecast"] and 0 <= result["terminal_value_pct_ev"] <= 1

def check_return_identity(irr, moic, years, tolerance=1e-9):
    return abs((1+irr)**years-moic) <= tolerance
