"""SEC company-facts retrieval; caller supplies a compliant identifying User-Agent."""
import os
import requests
import pandas as pd

SEC_CIK_ATVI = "0000718877"
COMPANY_FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

def fetch_company_facts(cik=SEC_CIK_ATVI, user_agent=None, timeout=30):
    agent = user_agent or os.getenv("MERIDIAN_SEC_USER_AGENT")
    if not agent:
        raise ValueError("Set MERIDIAN_SEC_USER_AGENT with an identifying contact string before SEC requests")
    response = requests.get(COMPANY_FACTS_URL.format(cik=str(cik).zfill(10)),
        headers={"User-Agent": agent, "Accept-Encoding": "gzip, deflate"}, timeout=timeout)
    response.raise_for_status()
    return response.json()

def companyfacts_to_frame(payload, tags, cutoff="2022-01-18", unit="USD"):
    """Extract requested US-GAAP facts and preserve filing date/accession/period."""
    rows = []
    cutoff = pd.Timestamp(cutoff)
    for tag in tags:
        fact = payload.get("facts", {}).get("us-gaap", {}).get(tag)
        if not fact:
            continue
        for unit_name, observations in fact.get("units", {}).items():
            if unit_name != unit:
                continue
            for obs in observations:
                filed = pd.to_datetime(obs.get("filed"), errors="coerce")
                if pd.isna(filed) or filed > cutoff:
                    continue
                rows.append({"tag": tag, "value": obs.get("val"), "unit": unit_name,
                    "start": obs.get("start"), "end": obs.get("end"), "filed": filed.date().isoformat(),
                    "form": obs.get("form"), "accession": obs.get("accn"), "fy": obs.get("fy"),
                    "fp": obs.get("fp"), "frame": obs.get("frame")})
    return pd.DataFrame(rows)
