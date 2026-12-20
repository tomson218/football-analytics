---
name: check-project
description: Run all checks of this project (Prettier, ESLint, types, build, generated files, code docs). Use after changing code, before saying a task is done, or when asked to verify, test or check the project.
---

# Check the project

Run the checks for the side you changed. The unit tests do not use a database or a real browser; the integration tests use the `test-db` service, and the end-to-end tests a real Chromium with the real API.

## Backend

From `backend/`:

```bash
python -m api.export_docs
python -m pytest          # needs: pip install -r requirements-dev.txt
python -m pytest -m integration   # needs: docker compose up -d test-db
```

Run the integration tests after changes to the ETL, the SQL or the API endpoints that read the database. They only use `football_dw_test`.

From the repository root (needs `pip install -r requirements-docs.txt`):

```bash
ruff check backend       # Args: sections that miss a parameter, functions with complexity above 6
radon cc backend -s -n B --exclude "backend/.venv/*"   # optional: complexity report per function
mkdocs build --strict    # builds the documentation site in site/
```

Then run the changed code. Do not run the ETL, training or migrations only to check a change: they overwrite data. Ask first.

## Frontend

From `frontend/`:

```bash
pnpm generate
pnpm format
pnpm exec eslint . --max-warnings 0
pnpm test
pnpm build
pnpm test:e2e      # needs: pnpm exec playwright install chromium, and the backend dependencies
```

Run the end-to-end tests after changes to the prediction form, the API client or the API.

## Generated files

`git status` must not show unexpected changes in `docs/api/` or `frontend/src/api/generated/`. A change there means a model, function or docstring changed: keep it with the change that caused it.

## Report

Say which checks ran and their result. Name everything that was not tested (integration tests, end-to-end tests, Docker, retraining).
