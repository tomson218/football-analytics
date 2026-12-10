---
name: add-view
description: Add or change an SQL view for reading data from the warehouse. Use when Python code needs new data from the database, or when a query with a join or an aggregate would be written in Python.
---

# Add a view

1. **Look for an existing view** in `backend/database/views/`. If one has exactly the fields you need, use it. Create a new one only for a different set of fields.
2. **Create** `backend/database/views/v_<name>.py`: a docstring with what it contains and `Used by:`, then `SQL` with `CREATE OR REPLACE VIEW v_<name> AS`.
   - Every table and every expression has an alias with `AS`, and every column has its table prefix. Use the table aliases listed in `CLAUDE.md`.
   - If the row order matters to the reader, add an `ORDER BY` that ends with a unique column. Without it, MySQL may return a different order each time.
3. **Register** it in `backend/database/views/__init__.py`.
4. **Use** it: `SELECT v.* FROM v_<name> AS v`, with no joins or aggregates in Python.
5. **Docs**: add it to the architecture diagram in `CLAUDE.md`, and tell the user to run `python database/main_dw_db.py` from `backend`, which creates the view without changing data.

## `v_matches_ml`

The train/test split depends on its row order, and the saved models were trained on `ORDER BY dv.division_code, f.match_id`. With another order, training matches end up in the test set and the AUC looks too good. Do not change it without retraining.
