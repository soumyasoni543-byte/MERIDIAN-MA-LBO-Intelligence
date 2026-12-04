PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS sources (
  source_id TEXT PRIMARY KEY, issuer TEXT NOT NULL, document TEXT NOT NULL,
  source_url TEXT NOT NULL, published_date TEXT, filing_date TEXT,
  period TEXT, currency TEXT, units TEXT, cutoff_status TEXT, notes TEXT
);
CREATE TABLE IF NOT EXISTS financial_facts (
  fact_id INTEGER PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(source_id),
  entity TEXT NOT NULL, metric TEXT NOT NULL, period TEXT NOT NULL,
  value REAL, currency TEXT NOT NULL, units TEXT NOT NULL,
  available_as_of TEXT NOT NULL, classification TEXT NOT NULL,
  UNIQUE(source_id, entity, metric, period)
);
CREATE TABLE IF NOT EXISTS assumptions (
  assumption_id INTEGER PRIMARY KEY, case_name TEXT NOT NULL, key TEXT NOT NULL,
  value REAL NOT NULL, units TEXT, description TEXT,
  UNIQUE(case_name, key)
);
CREATE TABLE IF NOT EXISTS model_runs (
  run_id INTEGER PRIMARY KEY, case_name TEXT NOT NULL, as_of_date TEXT NOT NULL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP, inputs_json TEXT NOT NULL,
  outputs_json TEXT NOT NULL
);
CREATE VIEW IF NOT EXISTS eligible_announcement_facts AS
 SELECT * FROM financial_facts WHERE date(available_as_of) <= date('2022-01-18');
