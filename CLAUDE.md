# CLAUDE.md

Guidance for Claude Code in this repository. Setup and results are described in [README.md](README.md), the API in [docs/API.md](docs/API.md), and the web app in [frontend/README.md](frontend/README.md).

## Architecture

```text
CSV -> raw_* tables -> clean (pandas, in memory) -> star schema -> views
v_matches_enriched, v_elo_timeseries -> statistical_analysis
v_data_stats       -> /predict/data-stats
v_matches_ml       -> prepare_data -> data_processing -> train_models -> .cbm models
catboost_6feat.cbm -> FastAPI (backend/api) -> React app (frontend)
```

- MySQL holds the raw tables, 5 dimensions, `fact_matches` and the views.
- The API loads the model file directly. Of its endpoints, only `/predict/data-stats` needs the database.
- The target is `HomeNoLose`: home win or draw = 1, away win = 0.

## Commands

From the repository root (`.env` is required, see README):

```bash
docker compose up -d       # everything: MySQL :3307, test MySQL :3308, API :8080, web :5173
docker compose up -d db    # database only
```

From `backend/`, with the venv active. Paths and imports depend on this working directory:

```bash
python database/main_dw_db.py                        # create schema
python database/etl/etl_raw_to_dw.py                 # truncates and reloads the warehouse
python -m statistical_analysis.run_stats
python -m statistical_analysis.stats.run_odds_stats
python -m statistical_analysis.visualisation_data    # opens chart windows
python ml_exploratory_analysis/prepare_data.py
python ml_exploratory_analysis/data_processing.py
python ml_exploratory_analysis/train_models.py       # slow; overwrites models and results
python ml_exploratory_analysis/testing.py
python -m uvicorn api.main:app --reload --port 8080
python -m api.export_docs                            # regenerate docs/api/
python -m pytest                                     # needs requirements-dev.txt
python -m pytest -m integration                      # needs the test-db service
```

From `frontend/` (use pnpm, not npm):

```bash
pnpm install
pnpm dev
pnpm format          # Prettier
pnpm format:check
pnpm lint
pnpm test            # Vitest
pnpm test:e2e        # Playwright; starts or reuses the API and the dev server
pnpm build           # includes type checking
```

For frontend changes, run `pnpm format`, `pnpm lint` (no errors or warnings), `pnpm test` and `pnpm build`, and `pnpm test:e2e` when the prediction form, the API client or the API changes. For backend changes, run `python -m pytest`. The unit tests do not use a database. For ETL, SQL or database API changes also run `python -m pytest -m integration` against the `test-db` service (`football_dw_test` on port 3308, data in memory), and say so if you could not. Integration tests live in `backend/tests/integration/`, are marked `integration`, and read their input from `tests/integration/data/`; never point them at `football_dw` or `backend/csv/`.

## Skills

Multi-step procedures are in `.claude/skills/`: `change-api`, `change-schema`, `add-view`, `add-component` and `check-project`. `run-pipeline` and `retrain-models` overwrite data, so only the user starts them.

## Keep in sync

- **API models** (fields, input ranges): define them only in `backend/api/models/`. Frontend types and Zod schemas are generated: run `python -m api.export_docs`, then `pnpm generate`. Never edit `frontend/src/api/generated/` and never write API types or schemas by hand.
- **API routes, models or docstrings**: run `python -m api.export_docs` and `pnpm generate`, and update `docs/API.md`. Every endpoint needs a `response_model`. Never edit `docs/api/` by hand.
- **Warehouse columns**: table definition, `MEASURES` in `load_fact_matches.py`, the views, and `constants.py`.
- **Allowed values** (results, country codes, leagues, weekdays): the lists are in `backend/common/constants.py`. Each CHECK is written in the SQL of `backend/database/tables/`, on the same line as its column (a comment goes after it), and inserts its list with `to_sql_list(...)`. Use `BETWEEN` for continuous number ranges (`month BETWEEN {MIN_MONTH} AND {MAX_MONTH}`), with both limits as constants, and `IN` for separate values. Never type the values into the SQL. A changed list does not affect an existing table: drop the old constraint and add it again.
- **Model features**: `FEATURE_COLUMNS_*` in `backend/common/constants.py`. Changing the 6-feature set also affects the API request, predict router and frontend form.
- **Pipeline steps**: both `backend/scripts/bat/` and `backend/scripts/sh/`.
- **Retraining**: update the metrics in README from `results/model_comparison.json`.
- **Tests**: after adding or removing tests, update the counts in the Tests table of README (`python -m pytest --collect-only -q`, with `-m integration`; `pnpm test`; `pnpm exec playwright test --list`).
- **Environment variables**: a new or removed variable goes into `.env.example` with a short comment.
- **Checks**: `.github/workflows/ci.yml` runs the checks of the `check-project` skill. A check added to one belongs in the other.
- **Dockerfiles**: each has a `development` stage (used by `docker-compose.yaml`) and a `production` stage (built by CI and published by `cd.yml`). Change both when dependencies or the start command change.

## Conventions

- Code, comments and docs are in English.
- Name boolean helpers and variables as positive predicates: `is_valid`, `has_elo` (Python) or `isDefined` (TypeScript), never `is_not_valid` or `isInvalid`.
- Backend: keep the code simple and direct. A function may do a few related steps (a script's `main()` runs the whole script in order, with short comments). Write a separate helper only when it is reused, tested or makes the code clearly easier to read; don't split code into one-line helpers.
- **WARNING: never use `import * as X`** (such as `import * as React`). Import the specific hook, function or type: `import { useState, type ReactNode } from 'react'`. ESLint reports this as a warning.
- **WARNING: simple conditions in JSX.** Show or hide an element with `{isOpen && <A />}`, never `{isOpen ? <A /> : null}`; use a ternary only to choose between two elements (`{isOpen ? <A /> : <B />}`). The condition is always a named variable, not a property or an expression. Give each comparison its own variable above the `return`, then combine them: `const isAboveMin = x > 7; const isBelowMax = x < 9; const isInRange = isAboveMin && isBelowMax;`. Never nest ternaries. ESLint reports these as warnings.
- Prefer semantic HTML5 tags (`header`, `section`, `article`, `footer`, `nav`, `ul`, `fieldset`, `hgroup`, headings) over `div`. Components use no `div`; for layout use a fragment, `span` or the CSS of `#root` in `index.css`. The only `div` is the React mount point in `index.html`.
- **WARNING: one component per file**, named after the component. Child components go in a subfolder next to their parent (`layout/footer/`, `prediction/field/`), and props shared by several components in `frontend/src/types/`. ESLint reports this as a warning. Exception: a shadcn/ui component in `components/ui/` stays in one file with all its parts (`Card.tsx` holds `Card`, `CardHeader`, ...); never split it.
- Frontend-only types live in `frontend/src/types/`, one per file. Only the props of a single component may stay in its file.
- Custom hooks, one per file, named `use-something.ts`: hooks that read data go in `frontend/src/api/queries/`, hooks that send data in `frontend/src/api/mutations/`, all others in `frontend/src/hooks/`.
- UI elements: use the shadcn/ui components in `components/ui/` (`Button`, `Card`, `Input`, `Label`, `Spinner`) instead of plain `button`, `input`, `label` or a hand-made loading icon. Add a new one with the shadcn CLI.
- Styles live in `frontend/src/index.css`: the brand palette in `@theme` (use `brand-*`, never a raw palette such as `indigo-*`), the shadcn/ui tokens (`--primary`, `--border`, ...) in `:root`, and one class per styled element written with `@apply`. These classes are outside any CSS layer, so they win over the Tailwind utilities inside the shadcn/ui components. JSX uses only these class names (`className="field-input"`), no Tailwind utilities; a computed value such as a bar width may use `style`.
- Prettier formats the frontend; do not format it by hand.
- Use clear names that say what a variable holds (`matches`, `connection`, `column`). In the backend the usual short names of the libraries are fine (`df`, `X_train`, `y_test`), and so are short loop variables in a one-line comprehension.
- Tests: pytest in `backend/tests/`, Vitest next to the tested file (`Name.test.tsx`), Playwright in `frontend/e2e/` (`name.spec.ts`), run against the real API. **Never use Jest or any package with Jest in its name**, including `@testing-library/jest-dom`.
- Every test stores the outcome in `result` and the correct value in `expected`, and compares them in one assertion. These two names are fine although they are generic. With `parametrize` or `it.each`, `expected` is a parameter. Mocked or invalid input belongs above `result`.
- Frontend tests are grouped with `describe`: the outer one names the component or function, nested ones the situation.
- Test functions need no docstring; their name says what is tested. Test modules do.
- A new function or component comes with its tests; a fixed bug with a test that fails without the fix.
- Keep the cyclomatic complexity of a function at 6 or less: ruff (`C901`) and ESLint (`complexity`) report more. Split a function that goes over it into readable steps instead of raising the limit. `radon cc backend -s` shows the score of each Python function.
- Delete unused code instead of keeping it.
- KISS and YAGNI: do not add a file, component, parameter or option that only one short caller needs; inline it. No checks for situations that cannot happen.
- The warehouse is a star schema: only `fact_matches` has foreign keys, and each one points to a dimension. Never link a dimension to another dimension; store the attributes it needs in the dimension itself.
- Primary and foreign keys are named `name_id` (`country_id`, `home_team_id`), never `name_key`.
- Schema changes need a script in `backend/database/migrations/` for existing databases.
- Python functions have a short docstring that says what they do. Add an `Args:` section only when the parameters need explaining, and then list all of them. The documentation site is built from the docstrings with MkDocs and mkdocstrings. After changing functions, run `ruff check backend` (an `Args:` section that misses a parameter) and `mkdocs build --strict` (parameters that do not exist) from the repository root. A new top-level package needs a page in `docs/python/` and an entry in `mkdocs.yml`.
- No blank lines between import statements in Python.
- Read queries: first write a view in `backend/database/views/`, then use it with `SELECT v.* FROM v_... AS v`; no inline joins or aggregates in Python. Each use has its own view when it reads different fields; uses that read the same fields share one view.
- SQL aliases: every table and every expression (`COUNT`, `SUM`, `AVG`, `CASE`...) has an alias with `AS`, and every column is prefixed with its table alias. Use the same table alias everywhere: `f` fact_matches, `dt` dim_date, `dv` dim_division, `ht`/`at` home/away dim_team, `t` dim_team, `s` dim_season, `c` dim_country, `rm` raw_Matches, `re` raw_eloRatings, `v` views.
- Shared constants belong in `backend/common/constants.py`: paths, domain values, column lists, colors, ML settings. A module keeps only its own SQL and constants that reference its functions.
- Python modules start with a docstring: `file.py — purpose`.
- API: routers stay thin; logic goes in `api/services/`.
- Frontend: React Query for server state, Zod with React Hook Form for forms, `@/` imports, 4 spaces for indentation (Prettier).
- JSON fields and form fields are snake_case, as in the backend models.
- Row order matters: the random split depends on the `ORDER BY` of `v_matches_ml`. Do not change it without retraining, or training rows leak into the test set.
- Feature order matters: models are trained on arrays without column names, so always build inputs with `FEATURE_COLUMNS_*`.

## Safety

- Never commit or print `.env`, and never hardcode credentials.
- The ETL truncates the warehouse and overwrites its own input files in `backend/csv/raw/` with rows filtered to `TOP_LEAGUES` and the date range. Widening those filters later needs the original Kaggle files. The CSVs are not in git, so check for a backup before running it.
- `docker compose down -v` deletes the database. Ask before running it, the ETL, or model training.

## Known issues

Do not treat these as intended behaviour. Remove each entry once fixed.

- `services/prediction/predict.py` compares P(home win or draw) with `1 / OddHome`, which covers a home win only, so `is_value_bet` is wrong.
- `train_models.py` uses a random split, so training data includes matches later than test matches.
- `clean.py` imputes with statistics from the full dataset, including test rows.
- Model results have no majority-class or bookmaker baseline.
- `export_raw.py` overwrites the ETL's input CSVs (see Safety).
- `sample_dw_queries.sql` queries Manchester City, but the warehouse has no Premier League matches.
- Python dependencies are unpinned.
