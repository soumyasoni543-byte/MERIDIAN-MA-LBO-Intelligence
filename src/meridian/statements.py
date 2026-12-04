import pandas as pd

def historical_analysis(facts: pd.DataFrame) -> pd.DataFrame:
    """Pivot sourced GAAP facts; missing metrics remain NaN."""
    return facts.pivot_table(index="period", columns="metric", values="value", aggfunc="first").sort_index()

def growth_rate(current, prior):
    if prior is None or pd.isna(prior) or prior == 0 or current is None or pd.isna(current):
        return float("nan")
    return current / prior - 1
