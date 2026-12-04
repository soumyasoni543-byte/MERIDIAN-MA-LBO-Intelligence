import pandas as pd
from scipy.optimize import brentq

def build_lbo(base_revenue, assumptions, years=5, entry_ebitda=None):
    """Simplified cash flow LBO with a senior term loan and junior debt tranche."""
    growth, margin = assumptions["revenue_growth"], assumptions["ebitda_margin"]
    rev=float(base_revenue); ebitda0=entry_ebitda if entry_ebitda is not None else rev*margin
    entry_ev=ebitda0*assumptions["entry_ev_ebitda"]
    fees=entry_ev*assumptions["entry_fees_pct_ev"]
    total_debt=ebitda0*assumptions["debt_to_ebitda"]
    term=total_debt*.8; junior=total_debt*.2
    # Minimum operating cash is funded at close and shown as a use. This keeps
    # cash at the modeled floor and prevents a cash plug from inflating returns.
    min_cash=float(assumptions["minimum_cash"])
    sponsor=entry_ev+fees+min_cash-total_debt
    rows=[]; prev_nwc=rev*assumptions["nwc_pct_revenue"]
    cash_balance=min_cash
    for y in range(1,years+1):
        rev*=1+growth; ebitda=rev*margin; da=rev*assumptions["da_pct_revenue"]
        ebit=ebitda-da
        begin_term,begin_junior=term,junior
        term_rate=assumptions.get("term_loan_interest_rate",assumptions["cash_interest_rate"])
        junior_rate=assumptions.get("junior_debt_interest_rate",assumptions["cash_interest_rate"])
        interest=begin_term*term_rate+begin_junior*junior_rate
        taxes=max(0,ebit-interest)*assumptions["tax_rate"]
        capex=rev*assumptions["capex_pct_revenue"]; nwc=rev*assumptions["nwc_pct_revenue"]
        change_nwc=nwc-prev_nwc
        cash_from_operations=ebitda-interest-taxes-capex-change_nwc
        cash_available=max(0,cash_balance-min_cash+cash_from_operations)
        amort=min(term, total_debt*.8*assumptions["term_loan_amortization_pct"])
        sweep=min(max(0,term-amort),max(0,cash_available-amort)*assumptions["sweep_pct"])
        term-=amort+sweep
        # Apply the same contractual sweep rate to junior debt only after the
        # senior tranche has been paid down; retain the unswept residual cash.
        residual=max(0,cash_available-amort-sweep)
        junior_repay=min(junior,residual*assumptions["sweep_pct"] if term <= 1e-9 else 0.0); junior-=junior_repay
        cash=cash_balance+cash_from_operations-amort-sweep-junior_repay
        net_income=max(0,ebit-interest)*(1-assumptions["tax_rate"])
        rows.append({"year":y,"revenue":rev,"ebitda":ebitda,"ebit":ebit,"interest":interest,"taxes":taxes,
                     "net_income":net_income,"capex":capex,"change_nwc":change_nwc,
                     "cash_begin":cash_balance,"cash_from_operations":cash_from_operations,"cash_available":cash_available,
                     "term_begin":begin_term,"term_interest":begin_term*term_rate,"junior_interest":begin_junior*junior_rate,
                     "term_amortization":amort,"term_sweep":sweep,"term_end":term,
                     "junior_begin":begin_junior,"junior_repayment":junior_repay,"junior_end":junior,"cash":cash})
        prev_nwc=nwc; cash_balance=cash
    exit_ebitda=rows[-1]["ebitda"]
    exit_ev=exit_ebitda*assumptions["exit_ev_ebitda"]
    exit_equity=exit_ev-term-junior+rows[-1]["cash"]
    moic=exit_equity/sponsor
    irr=moic**(1/years)-1 if moic>=0 else float("nan")
    return {"entry_ev":entry_ev,"entry_fees":fees,"minimum_cash_funded":min_cash,"initial_debt":total_debt,"sponsor_equity":sponsor,
            "term_initial":total_debt*.8,"junior_initial":total_debt*.2,"schedule":pd.DataFrame(rows),
            "exit_ev":exit_ev,"exit_debt":term+junior,"exit_cash":rows[-1]["cash"],
            "exit_equity":exit_equity,"moic":moic,"irr":irr}

def sensitivity(base_revenue, assumptions, entry_multiples, exit_multiples, years=5, entry_ebitda=None):
    out=[]
    for entry in entry_multiples:
        for exit_ in exit_multiples:
            a={**assumptions,"entry_ev_ebitda":float(entry),"exit_ev_ebitda":float(exit_)}
            r=build_lbo(base_revenue,a,years,entry_ebitda=entry_ebitda)
            out.append({"entry_multiple":entry,"exit_multiple":exit_,"irr":r["irr"],"moic":r["moic"]})
    return pd.DataFrame(out).pivot(index="entry_multiple",columns="exit_multiple",values="irr")

def break_even_exit_multiple(base_revenue, assumptions, target_irr=0.20, years=5, entry_ebitda=None):
    """Solve the exit EV/EBITDA multiple required to meet a target sponsor IRR."""
    def gap(exit_multiple):
        a={**assumptions,"exit_ev_ebitda":exit_multiple}
        target_moic=(1+target_irr)**years
        return build_lbo(base_revenue,a,years,entry_ebitda=entry_ebitda)["moic"]-target_moic
    lo,hi=0.0,60.0
    low_gap,high_gap=gap(lo),gap(hi)
    if low_gap*high_gap>0:
        return None
    return float(brentq(gap,lo,hi))
