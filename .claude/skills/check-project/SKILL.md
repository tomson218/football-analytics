---
name: check-project
description: Run all checks of this project (Prettier, ESLint, types, build, generated files, code docs). Use after changing code, before saying a task is done, or when asked to verify, test or check the project.
---

# Check the project

There are no automated tests, so these checks are the minimum. Run the ones for the side you changed.

## Backend

From `backend/`:

```bash
python -m common.export_code_docs    # fails if a function or parameter is undocumented
python -m api.export_docs
```

Then run the changed code. Do not run the ETL, training or migrations only to check a change: they overwrite data. Ask first.

## Frontend

From `frontend/`:

```bash
pnpm generate
pnpm format
pnpm exec eslint . --max-warnings 0
pnpm build
```

## Generated files

`git status` must not show unexpected changes in `docs/api/`, `docs/python/` or `frontend/src/api/generated/`. A change there means a model, function or docstring changed: keep it with the change that caused it.

## Report

Say which checks ran and their result. Name everything that was not tested (database, Docker, browser, retraining).
