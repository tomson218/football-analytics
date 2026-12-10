---
name: run-pipeline
description: Build the data warehouse from the CSV files by creating the schema and running the ETL. Deletes and reloads all warehouse data.
disable-model-invocation: true
---

# Run the data pipeline

The ETL truncates every warehouse table and overwrites the CSV files in `backend/csv/raw/` with filtered rows.

1. **Check the backup**: ask the user whether the original Kaggle CSV files are saved outside `backend/csv/raw/`. Stop if they are not sure.
2. **Check the database**: `docker compose ps` must show `db` as healthy. If not: `docker compose up -d db`.
3. **Check for old tables**: a database with `*_key` columns must be migrated first, or the ETL empties the tables and then fails. Follow "Upgrading an existing database" in `README.md`.
4. From `backend/`, with the virtual environment active:

   ```bash
   python database/main_dw_db.py
   python database/etl/etl_raw_to_dw.py
   ```

5. **Verify**: the summary at the end shows the number of records in each table. With the default leagues and dates, `fact_matches` has 8,621. Stop and report if any table is empty or a step printed an error (`[-]`).
