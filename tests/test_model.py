import sys
from pathlib import Path
import pandas as pd
import pytest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from meridian.data import load_announcement_data, load_retrospective_data
from meridian.forecast import integrated_forecast
from meridian.valuation import dcf
from meridian.lbo import build_lbo, break_even_exit_multiple, sensitivity
from meridian.deal import sources_uses, actual_deal_terms, purchase_price_allocation, pro_forma_eps
from meridian.risk import monte_carlo_lbo
from meridian.sec_data import companyfacts_to_frame
from meridian.validation import check_debt_rollforward, check_sources_uses, check_return_identity
from meridian.three_statement import project_three_statements
from meridian.comps import trading_comps, precedent_analysis

@pytest.fixture
def assumptions():
    return {"revenue_growth":.06,"ebitda_margin":.42,"da_pct_revenue":.025,"capex_pct_revenue":.03,
      "nwc_pct_revenue":.02,"tax_rate":.21,"entry_ev_ebitda":18.,"exit_ev_ebitda":16.,
      "entry_fees_pct_ev":.02,"debt_to_ebitda":5.,"cash_interest_rate":.075,
      "term_loan_amortization_pct":.01,"minimum_cash":500.,"sweep_pct":.75}

def test_cutoff_and_retrospective_are_separate():
    data=load_announcement_data()
    assert (data.published_date<=pd.Timestamp("2022-01-18")).all()
    assert not data.period.eq("FY2021").any()
    assert "FY2021" in load_retrospective_data().period.values

def test_forecast_and_dcf(assumptions):
    f=integrated_forecast(8086,assumptions)
    assert len(f)==5 and (f.ufcf>0).all()
    assert dcf(f,.09,.025)["enterprise_value"]>0
    with pytest.raises(ValueError): dcf(f,.02,.03)

def test_lbo_reconciles_and_return_identity(assumptions):
    r=build_lbo(8086,assumptions)
    assert check_debt_rollforward(r["schedule"])
    assert check_return_identity(r["irr"],r["moic"],5)
    assert r["sponsor_equity"]+r["initial_debt"]==pytest.approx(r["entry_ev"]+r["entry_fees"]+r["minimum_cash_funded"])
    assert break_even_exit_multiple(8086,assumptions,.20,5) is not None

def test_actual_deal_is_not_lbo():
    assert "not an LBO" in actual_deal_terms()["classification"]
    s=sources_uses(100,0,5,60)
    assert check_sources_uses(s)

def test_sec_facts_exclude_lookahead():
    payload={"facts":{"us-gaap":{"Revenues":{"units":{"USD":[
      {"val":10,"filed":"2021-11-03","end":"2021-09-30","accn":"a"},
      {"val":20,"filed":"2022-02-25","end":"2021-12-31","accn":"b"}]}}}}}
    frame=companyfacts_to_frame(payload,["Revenues"])
    assert frame.value.tolist()==[10]

def test_integrated_statements_balance():
    f=project_three_statements(9052, {"revenue_growth":.06,"ebitda_margin":.42,
        "da_pct_revenue":.025,"capex_pct_revenue":.03,"tax_rate":.21,
        "minimum_cash":500,"revolver_limit":2000,"revolver_interest_rate":.09,
        "term_loan_interest_rate":.07})
    assert len(f)==5
    # Opening balance sheet inputs are reported in whole USD millions; allow
    # sub-$1mm drift from the source rounding while testing the integrated bridge.
    assert f.balance_check.abs().max()<1.0
    assert f.funding_shortfall.max()==0

def test_sourced_peer_and_precedent_multiples():
    peers=pd.read_csv(ROOT/"financial_data/comparable_companies_template.csv")
    comps=trading_comps(peers.rename(columns={"shares_outstanding_m":"shares_outstanding_m"}))
    assert set(comps.company)=={"Electronic Arts","Take-Two Interactive"}
    assert comps.ev_ebitda.between(15,35).all()
    deals=pd.read_csv(ROOT/"financial_data/precedent_transactions_template.csv")
    assert precedent_analysis(deals).ev_ebitda.iloc[0]>35

def test_purchase_accounting_and_eps_bridge():
    ppa=purchase_price_allocation(1000,800,100,50,0)
    assert ppa["net_identifiable_assets"]==pytest.approx(700)
    assert ppa["goodwill"]==pytest.approx(350)
    eps=pro_forma_eps(1000,5000,1000,100,200,100,50)
    assert eps["buyer_eps"]==pytest.approx(5.0)
    assert eps["pro_forma_eps"]==pytest.approx(5.5)
    assert eps["accretion_dilution_pct"]==pytest.approx(.10)

def test_lbo_sensitivity_direction_and_minimum_cash(assumptions):
    result=build_lbo(9052,assumptions,5,entry_ebitda=3305)
    assert result["sponsor_equity"]+result["initial_debt"]==pytest.approx(
        result["entry_ev"]+result["entry_fees"]+result["minimum_cash_funded"])
    schedule=result["schedule"]
    assert (schedule.loc[schedule.term_end>1e-9,"junior_repayment"]==0).all()
    table=sensitivity(9052,assumptions,[18],[12,16,20],5,entry_ebitda=3305)
    assert table.loc[18,12] < table.loc[18,16] < table.loc[18,20]

def test_monte_carlo_is_seeded_and_ordered(assumptions):
    first,summary=monte_carlo_lbo(9052,assumptions,100,seed=321,entry_ebitda=3305)
    second,_=monte_carlo_lbo(9052,assumptions,100,seed=321,entry_ebitda=3305)
    pd.testing.assert_frame_equal(first,second)
    assert len(first)==100
    assert summary["irr"]["p10"] <= summary["irr"]["median"] <= summary["irr"]["p90"]
