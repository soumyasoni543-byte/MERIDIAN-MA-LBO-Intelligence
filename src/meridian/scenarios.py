def scenario_assumptions(base):
    return {
      "Bear": {**base,"revenue_growth":base["revenue_growth"]-0.04,"ebitda_margin":base["ebitda_margin"]-0.06,"exit_ev_ebitda":base["exit_ev_ebitda"]-3},
      "Base": dict(base),
      "Bull": {**base,"revenue_growth":base["revenue_growth"]+0.03,"ebitda_margin":base["ebitda_margin"]+0.04,"exit_ev_ebitda":base["exit_ev_ebitda"]+2},
    }
