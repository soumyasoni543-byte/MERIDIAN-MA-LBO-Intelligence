import json, sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from meridian.data import load_announcement_data
from meridian.lbo import build_lbo, sensitivity, break_even_exit_multiple
from meridian.scenarios import scenario_assumptions
from meridian.risk import monte_carlo_lbo
from meridian.deal import actual_deal_terms, purchase_price_allocation, synergy_schedule, pro_forma_eps, sources_uses
from meridian.exports import export_csv, export_excel
from meridian.forecast import integrated_forecast
from meridian.three_statement import project_three_statements
from meridian.valuation import wacc, dcf, multiple_summary
from meridian.database import initialize_database, ingest_source_files

st.set_page_config(page_title="MERIDIAN | M&A and LBO Intelligence",layout="wide")
st.markdown("""<style>.stApp{background:#f5f7fa;color:#14243a}.block-container{padding-top:1.5rem}.meridian-title{color:#102a43;font-size:2.2rem;font-weight:750}.stMetric{background:white;border:1px solid #dbe2ea;padding:12px;border-radius:8px}</style>""",unsafe_allow_html=True)
st.markdown('<div class="meridian-title">MERIDIAN</div><div style="color:#b08d32">M&A and LBO Intelligence Engine</div>',unsafe_allow_html=True)
st.caption("Announcement-date information set: January 18, 2022 · Actual Microsoft deal terms are separate from the hypothetical sponsor case")
@st.cache_resource
def initialize_local_store():
    db_path=ROOT/"financial_data"/"meridian.sqlite"
    initialize_database(db_path,ROOT/"python_SQL"/"schema.sql")
    ingest_source_files(db_path,ROOT/"financial_data"/"source_inventory.csv",ROOT/"financial_data"/"announcement_historical.csv")
    return db_path

initialize_local_store()
facts=load_announcement_data()
assumptions=json.loads((ROOT/"financial_data/model_assumptions.json").read_text())
with st.sidebar:
    st.header("Hypothetical LBO assumptions")
    assumptions["revenue_growth"]=st.slider("Annual revenue growth",-0.05,0.20,float(assumptions["revenue_growth"]),.005)
    assumptions["ebitda_margin"]=st.slider("EBITDA margin",.20,.60,float(assumptions["ebitda_margin"]),.01)
    assumptions["debt_to_ebitda"]=st.slider("Entry leverage (x)",2.0,7.0,float(assumptions["debt_to_ebitda"]),.25)
    assumptions["entry_ev_ebitda"]=st.slider("Entry EV / EBITDA",8.0,30.0,float(assumptions["entry_ev_ebitda"]),.5)
    assumptions["exit_ev_ebitda"]=st.slider("Exit EV / EBITDA",8.0,30.0,float(assumptions["exit_ev_ebitda"]),.5)
    trials=st.select_slider("Monte Carlo trials",options=[500,1000,2500,5000],value=1000)

tabs=st.tabs(["Overview","Historical & sources","Integrated 3-Statement","Valuation & M&A","Hypothetical LBO","Risk & sensitivity","Exports"])
with tabs[0]:
    deal=actual_deal_terms(); a,b,c=st.columns(3)
    a.metric("Actual offer",f"${deal['price_per_share_usd']:.2f} / share")
    b.metric("Announced value",f"${deal['announced_value_usd_bn_inclusive_net_cash']:.1f}bn","Inclusive of target net cash")
    c.metric("Transaction type","Strategic acquisition","Not an LBO")
    st.info("Equity purchase consideration and standalone enterprise value are not calculated without a fully sourced diluted share count and closing balance-sheet bridge.")
    st.markdown("**Historical cutoff:** latest full-year filing: FY2020; latest quarterly filing: Q3 2021. FY2021 actual results are retrospective only.")
with tabs[1]:
    st.subheader("Sourced announcement-date financial facts")
    st.dataframe(facts[["metric","period","value","currency","units","source_id","published_date","source_url"]],width="stretch")
    st.caption("Blank or unavailable values remain unfilled; values are reported GAAP unless identified otherwise.")
with tabs[2]:
    st.subheader("Five-year integrated stand-alone forecast")
    st.caption("Q3 2021 reported balance sheet opens the forecast; income statement and cash-flow drivers are editable assumptions. This is a stand-alone target model, not the Microsoft combination or sponsor LBO.")
    growth=st.slider("Forecast annual revenue growth",-0.05,0.20,float(assumptions["revenue_growth"]),.005,key="stmt_growth")
    margin=st.slider("Forecast EBITDA margin",.20,.60,float(assumptions["ebitda_margin"]),.01,key="stmt_margin")
    stmt_assumptions={**assumptions,"revenue_growth":growth,"ebitda_margin":margin}
    latest_ttm=(float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("FY2020"),"value"].iloc[0])
        +float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2021"),"value"].iloc[0])
        -float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2020"),"value"].iloc[0]))
    stmt=project_three_statements(latest_ttm,stmt_assumptions,years=5)
    st.dataframe(stmt[["year","revenue","ebitda","da","ebit","interest","taxes","net_income","cfo","capex","cff","cash","revolver","assets","liabilities","equity","balance_check","funding_shortfall"]].round(1),width="stretch")
    if stmt.balance_check.abs().max()<1.0 and stmt.funding_shortfall.max()<0.01:
        st.success("Forecast balance sheet reconciles within $1mm of rounded reported opening balances; minimum cash is funded within the modeled revolver capacity.")
    else:
        st.warning("Check balance-sheet reconciliation and liquidity shortfall columns.")
    st.plotly_chart(px.line(stmt,x="year",y=["revenue","ebitda","net_income"],markers=True,title="Forecast income statement (USD mm)"),width="stretch")
    st.plotly_chart(px.line(stmt,x="year",y=["cash","revolver"],markers=True,title="Forecast liquidity (USD mm)"),width="stretch")
with tabs[3]:
    st.subheader("Illustrative DCF valuation")
    st.caption("Forecast and discount-rate inputs below are editable modeling assumptions, not market data reported by Activision Blizzard.")
    v1,v2,v3=st.columns(3)
    rf=v1.number_input("Risk-free rate",value=.02,step=.005,format="%.3f")
    beta=v2.number_input("Levered beta",value=1.0,step=.1)
    erp=v3.number_input("Equity risk premium",value=.055,step=.005,format="%.3f")
    v4,v5,v6=st.columns(3)
    cod=v4.number_input("Pre-tax cost of debt",value=.05,step=.005,format="%.3f")
    tax=v5.number_input("Tax rate",value=float(assumptions["tax_rate"]),step=.01,format="%.3f")
    tg=v6.number_input("Terminal growth",value=.025,step=.005,format="%.3f")
    v7,v8=st.columns(2)
    equity_weight=v7.number_input("Illustrative equity weight",value=.80,step=.05,format="%.2f")
    debt_weight=v8.number_input("Illustrative debt weight",value=.20,step=.05,format="%.2f")
    if abs(equity_weight+debt_weight-1.0)>.001:
        st.warning("Equity and debt weights must sum to 100%.")
    base_rev_dcf=(float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("FY2020"),"value"].iloc[0])
        +float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2021"),"value"].iloc[0])
        -float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2020"),"value"].iloc[0]))
    forecast_assumptions={**assumptions,"tax_rate":tax}
    forecast=integrated_forecast(base_rev_dcf,forecast_assumptions,5)
    discount=wacc(rf,beta,erp,cod,tax,equity_value=equity_weight,debt_value=debt_weight) if abs(equity_weight+debt_weight-1.0)<=.001 else float("nan")
    try:
        dcf_result=dcf(forecast,discount,tg)
        st.metric("Illustrative DCF enterprise value",f"${dcf_result['enterprise_value']:,.0f}mm",f"WACC {discount:.1%}")
        st.dataframe(forecast.round(1),width="stretch")
    except ValueError as exc:
        st.error(str(exc))
    st.subheader("Trading comparables / precedent transactions")
    comps_path=ROOT/"financial_data"/"comparable_companies_template.csv"
    comps=pd.read_csv(comps_path)
    precedents=pd.read_csv(ROOT/"financial_data"/"precedent_transactions_template.csv")
    if comps.empty:
        st.info("No peer observations are populated. Add sourced observations to the template; MERIDIAN will calculate EV / Revenue and EV / EBITDA summaries when values are available.")
    else:
        comps["market_cap_mm"]=comps.share_price_usd*comps.shares_outstanding_m
        comps["enterprise_value_mm"]=comps.market_cap_mm+comps.debt_mm-comps.cash_mm-comps.short_term_investments_mm
        comps["ev_revenue"]=comps.enterprise_value_mm/comps.revenue_ltm_mm
        comps["ev_ebitda"]=comps.enterprise_value_mm/comps.ebitda_ltm_mm
        st.dataframe(comps[["company","market_price_date","market_cap_mm","enterprise_value_mm","revenue_ltm_mm","ebitda_ltm_mm","ev_revenue","ev_ebitda","source_url","notes"]],width="stretch")
        st.json(multiple_summary(comps,"ev_ebitda"))
    if precedents.empty:
        st.info("No precedent observations are populated. Enter individually sourced transactions in the precedent template.")
    else:
        precedents["calculated_ev_ebitda"]=precedents.enterprise_value_mm / precedents.ebitda_ltm_mm
        st.dataframe(precedents,width="stretch")
        st.json(multiple_summary(precedents,"calculated_ev_ebitda"))
    st.subheader("Hypothetical purchase accounting and synergy inputs")
    st.caption("These controls model a hypothetical transaction and do not describe the Microsoft deal's undisclosed closing accounting.")
    p1,p2,p3,p4=st.columns(4)
    consideration=p1.number_input("Consideration (USD mm)",value=50000.0,step=1000.0)
    assets_fv=p2.number_input("Fair value identifiable assets (USD mm)",value=25000.0,step=1000.0)
    liabilities_fv=p3.number_input("Fair value assumed liabilities (USD mm)",value=15000.0,step=1000.0)
    nci=p4.number_input("NCI / prior interest (USD mm)",value=0.0,step=100.0)
    ppa=purchase_price_allocation(consideration,assets_fv,liabilities_fv,nci,0)
    st.write({"Identifiable net assets":ppa["net_identifiable_assets"],"Illustrative goodwill":ppa["goodwill"]})
    s1,s2,s3=st.columns(3)
    rev_syn=s1.number_input("Annual revenue synergy at run-rate (USD mm)",value=500.0,step=50.0)
    cost_syn=s2.number_input("Annual cost synergy at run-rate (USD mm)",value=300.0,step=50.0)
    contrib=s3.number_input("Revenue synergy contribution margin",value=.35,step=.05,format="%.2f")
    st.dataframe(pd.DataFrame(synergy_schedule(rev_syn,cost_syn,[.25,.50,.75,1.0,1.0],tax,5,contrib)),width="stretch")
    st.subheader("Illustrative pro forma EPS bridge")
    e1,e2,e3=st.columns(3)
    target_ni=e1.number_input("Target net income (USD mm)",value=1000.0,step=100.0)
    buyer_ni=e2.number_input("Acquirer net income (USD mm)",value=5000.0,step=100.0)
    buyer_shares=e3.number_input("Acquirer diluted shares (mm)",value=1000.0,min_value=1.0,step=100.0)
    e4,e5,e6,e7=st.columns(4)
    shares_issued=e4.number_input("New shares issued (mm)",value=0.0,step=50.0)
    after_tax_syn=e5.number_input("After-tax synergies (USD mm)",value=200.0,step=50.0)
    financing_cost=e6.number_input("After-tax financing cost (USD mm)",value=100.0,step=25.0)
    amortization=e7.number_input("Incremental amortization (USD mm)",value=50.0,step=25.0)
    pf=pro_forma_eps(target_ni,buyer_ni,buyer_shares,shares_issued,after_tax_syn,financing_cost,amortization)
    st.caption(f"Illustrative pro forma EPS: ${pf['pro_forma_eps']:.2f}; EPS accretion / dilution: {pf['accretion_dilution_pct']:.1%}.")
    st.subheader("Hypothetical financing bridge")
    f1,f2=st.columns(2)
    fee_rate=f1.number_input("Transaction fee assumption",value=.02,step=.005,format="%.3f")
    debt_pct=f2.number_input("Debt funding as % of consideration",value=.60,step=.05,format="%.2f")
    bridge=sources_uses(consideration,0,consideration*fee_rate,consideration*debt_pct)
    st.write({"Uses":bridge["uses"],"Debt source":bridge["debt_sources"],"Sponsor equity":bridge["sponsor_equity"],"Sources less uses check":bridge["check"]})
with tabs[4]:
    st.subheader("Hypothetical Activision Blizzard sponsor LBO")
    st.warning("Illustrative buyout assumptions; this is not the Microsoft transaction.")
    base_rev=float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("FY2020"),"value"].iloc[0])
    base_rev=base_rev+float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2021"),"value"].iloc[0])-float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2020"),"value"].iloc[0])
    entry_ebitda=float(facts.loc[facts.metric.eq("ebitda_ltm"),"value"].iloc[0])
    result=build_lbo(base_rev,assumptions,5,entry_ebitda=entry_ebitda)
    m1,m2,m3,m4=st.columns(4)
    m1.metric("Sponsor equity",f"${result['sponsor_equity']:,.0f}mm")
    m2.metric("Exit equity",f"${result['exit_equity']:,.0f}mm")
    m3.metric("MOIC",f"{result['moic']:.2f}x")
    m4.metric("Sponsor IRR",f"{result['irr']:.1%}")
    st.dataframe(result["schedule"].round(1),width="stretch")
    st.plotly_chart(px.line(result["schedule"],x="year",y=["term_end","junior_end"],markers=True,title="Debt balances (USD mm)"),width="stretch")
with tabs[5]:
    base_rev=float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("FY2020"),"value"].iloc[0])
    base_rev=base_rev+float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2021"),"value"].iloc[0])-float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2020"),"value"].iloc[0])
    entry_ebitda=float(facts.loc[facts.metric.eq("ebitda_ltm"),"value"].iloc[0])
    cases=scenario_assumptions(assumptions); rows=[]
    for name, case in cases.items():
        r=build_lbo(base_rev,case,5,entry_ebitda=entry_ebitda); rows.append({"scenario":name,"IRR":r["irr"],"MOIC":r["moic"]})
    st.subheader("Scenario comparison"); st.dataframe(pd.DataFrame(rows).style.format({"IRR":"{:.1%}","MOIC":"{:.2f}x"}),width="stretch")
    sens=sensitivity(base_rev,assumptions,[12,15,18,21,24],[10,12,14,16,18],5,entry_ebitda=entry_ebitda)
    st.subheader("Entry / exit multiple IRR sensitivity"); st.dataframe(sens.style.format("{:.1%}"),width="stretch")
    breakeven=break_even_exit_multiple(base_rev,assumptions,.20,5,entry_ebitda=entry_ebitda)
    st.metric("Exit multiple for 20% target IRR",f"{breakeven:.2f}x" if breakeven is not None else "Not bracketed")
    if st.button("Run Monte Carlo"):
        mc,summary=monte_carlo_lbo(base_rev,assumptions,trials,assumptions["seed"],entry_ebitda=entry_ebitda)
        st.json(summary); st.plotly_chart(px.histogram(mc,x="irr",nbins=40,title="Illustrative sponsor IRR distribution"),width="stretch")
with tabs[6]:
    st.subheader("Export analysis")
    base_rev=float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("FY2020"),"value"].iloc[0])
    base_rev=base_rev+float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2021"),"value"].iloc[0])-float(facts.loc[facts.metric.eq("net_revenue")&facts.period.eq("9M-2020"),"value"].iloc[0])
    entry_ebitda=float(facts.loc[facts.metric.eq("ebitda_ltm"),"value"].iloc[0])
    if st.button("Create CSV and Excel exports"):
        r=build_lbo(base_rev,assumptions,5,entry_ebitda=entry_ebitda); out=ROOT/"financial_data"/"exports"
        export_csv(r["schedule"],out/"hypothetical_lbo_schedule.csv")
        export_excel({"LBO Schedule":r["schedule"],"Source Facts":facts},out/"meridian_analysis.xlsx")
        st.success(f"Saved to {out}")
