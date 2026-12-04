import json, sqlite3
from pathlib import Path
import pandas as pd

def initialize_database(db_path, schema_path):
    db_path=Path(db_path); db_path.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.executescript(Path(schema_path).read_text(encoding="utf-8"))

def ingest_source_files(db_path, inventory_path, facts_path):
    sources=pd.read_csv(inventory_path)
    facts=pd.read_csv(facts_path)
    sources=sources.astype(object).where(pd.notna(sources),None)
    facts=facts.astype(object).where(pd.notna(facts),None)
    with sqlite3.connect(db_path) as con:
        con.execute("DELETE FROM financial_facts")
        con.execute("DELETE FROM sources")
        sources.to_sql("sources",con,if_exists="append",index=False)
        facts.assign(entity="Activision Blizzard").to_sql("_facts",con,if_exists="replace",index=False)
        con.execute("""INSERT OR REPLACE INTO financial_facts(source_id,entity,metric,period,value,currency,units,available_as_of,classification)
          SELECT source_id,entity,metric,period,value,currency,units,available_as_of,classification FROM _facts""")
        con.execute("DROP TABLE _facts")

def save_model_run(db_path, case_name, as_of_date, inputs, outputs):
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO model_runs(case_name,as_of_date,inputs_json,outputs_json) VALUES (?,?,?,?)",
                    (case_name,as_of_date,json.dumps(inputs),json.dumps(outputs,default=str)))
