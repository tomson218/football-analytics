---
name: check-project
description: Run all checks of this project (Prettier, ESLint, types, build, generated files, code docs). Use after changing code, before saying a task is done, or when asked to verify, test or check the project.
---

# Check the project

Run the checks for the side you changed. The unit tests do not use a database or a real browser.

## Backend

From `backend/`:

```bash
python -m api.export_docs
python -m pytest          # needs: pip install -r requirements-dev.txt
```

From the repository root (needs `pip install -r requirements-docs.txt`):

```bash
ruff check backend       # missing descriptions of functions and parameters
mkdocs build --strict    # builds the documentation site in site/
git grep -nE "(^|[ (,*])_([ ,):=]|$)" -- "backend/*.py"    # must print nothing
```

`ruff` does not notice a function without any `Args:` section: check new functions yourself.

Then run the changed code. Do not run the ETL, training or migrations only to check a change: they overwrite data. Ask first.

## Frontend

From `frontend/`:

```bash
pnpm generate
pnpm format
pnpm exec eslint . --max-warnings 0
pnpm test
pnpm build
```

## Generated files

`git status` must not show unexpected changes in `docs/api/` or `frontend/src/api/generated/`. A change there means a model, function or docstring changed: keep it with the change that caused it.

## Report

Say which checks ran and their result. Name everything that was not tested (database, Docker, browser, retraining).
