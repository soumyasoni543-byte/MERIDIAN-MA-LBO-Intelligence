import numpy as np
import pandas as pd
from .lbo import build_lbo

def monte_carlo_lbo(base_revenue, assumptions, trials=5000, seed=42, entry_ebitda=None):
    rng=np.random.default_rng(seed); results=[]
    for _ in range(trials):
        a={**assumptions,
           "revenue_growth":float(np.clip(rng.normal(assumptions["revenue_growth"],.025),-.05,.18)),
           "ebitda_margin":float(np.clip(rng.normal(assumptions["ebitda_margin"],.035),.15,.65)),
           "exit_ev_ebitda":float(np.clip(rng.normal(assumptions["exit_ev_ebitda"],2.0),5,30))}
        r=build_lbo(base_revenue,a,assumptions.get("forecast_years",5),entry_ebitda=entry_ebitda)
        results.append({"irr":r["irr"],"moic":r["moic"]})
    df=pd.DataFrame(results)
    summary={m:{"p10":float(df[m].quantile(.1)),"median":float(df[m].median()),"p90":float(df[m].quantile(.9)),"probability_negative_irr":float((df[m]<0).mean()) if m=="irr" else None} for m in df}
    return df,summary
