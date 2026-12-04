from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "financial_data"
AS_OF = "2022-01-18"

def load_announcement_data(path=DATA / "announcement_historical.csv"):
    df = pd.read_csv(path)
    df["available_as_of"] = pd.to_datetime(df["available_as_of"])
    df["published_date"] = pd.to_datetime(df["published_date"])
    eligible = df[df.available_as_of <= pd.Timestamp(AS_OF)].copy()
    if not (eligible.published_date <= pd.Timestamp(AS_OF)).all():
        raise ValueError("Look-ahead data detected in announcement dataset")
    return eligible

def load_retrospective_data(path=DATA / "retrospective_actuals.csv"):
    return pd.read_csv(path)
