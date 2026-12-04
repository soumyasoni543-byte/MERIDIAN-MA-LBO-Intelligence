from pathlib import Path
import pandas as pd

def export_csv(frame, path):
    Path(path).parent.mkdir(parents=True,exist_ok=True); frame.to_csv(path,index=False)

def export_excel(sheets, path):
    """Write analysis sheets only; callers choose output path (never default to excel_Model)."""
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with pd.ExcelWriter(path,engine="openpyxl") as writer:
        for name, frame in sheets.items(): frame.to_excel(writer,sheet_name=name[:31],index=False)
