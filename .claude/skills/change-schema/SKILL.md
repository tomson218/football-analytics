---
name: change-schema
description: Add, rename or change a table column, key, CHECK constraint or allowed value in the data warehouse, including the migration for existing databases. Use for any change in backend/database/tables or to leagues, countries or other allowed values.
---

# Change the warehouse schema

`CREATE TABLE IF NOT EXISTS` skips existing tables, so every change needs the table definition **and** a migration.

1. **Table**: edit the SQL in `backend/database/tables/`.
   - Primary and foreign keys are named `name_id`.
   - Keep the star: foreign keys only in `fact_matches`, never from one dimension to another.
   - Write the CHECK on the same line as its column, with any `--` comment after it, named `chk_<table>_<column>`.
   - Continuous range: `BETWEEN {MIN_X} AND {MAX_X}`. Separate values: `IN ({to_sql_list(LIST)})`. Limits and lists come from `backend/common/constants.py`.
   - Text columns need `COLLATE utf8mb4_bin`, otherwise `'h'` passes as `'H'`.
   - Before adding a CHECK, look at the real values in the data: a check that is too strict stops the ETL.
   - Raw tables have no checks; they accept the source data as it is.
2. **Migration**: add `backend/database/migrations/<what_it_does>.py` with (name, SQL) pairs passed to `run_migration`. It must not delete data. For a changed list, drop the old constraint and add it again.
3. **ETL**: update the column lists (`RAW_MATCHES_COLUMNS`, `MEASURES` in `load_fact_matches.py`, the `INSERT_SQL` of the dimension) and the cleaning step.
4. **Views**: update the views that read the column. Do not change the `ORDER BY` of `v_matches_ml`.
5. **Queries**: update `backend/database/sample_dw_queries.sql`.
6. **README**: add the migration to "Upgrading an existing database".
7. Check the docstrings: `ruff check backend` and `mkdocs build --strict` from the repository root.

## Testing

Never test on the user's database. If MySQL is installed, start a temporary server with its own data folder and port, and check:

- a new database gets the change and the ETL runs,
- a database created by the old code, then migrated, has unchanged data,
- each new CHECK rejects an invalid value.

If that is not possible, say the change was not tested on a database.
