# Football Analytics

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-9.7-4479A1?logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

A data warehouse of football matches from five top European leagues, fed by an ETL pipeline from raw CSV files into a MySQL database, together with a statistical analysis of the loaded data and CatBoost models that predict whether the home team avoids defeat.

## Preview

Charts generated from the data in the warehouse (8,621 matches from the 2020/21–2024/25 seasons).

![Elo rating over time for top teams](docs/images/charts/elo_time_series.png)

| Elo rating distribution by league | Shots on target vs goals |
|---|---|
| ![Elo rating distribution by league](docs/images/charts/elo_by_league.png) | ![Regression: shots on target vs goals](docs/images/charts/shots_vs_goals.png) |

### Prediction app

The web app sends bookmaker odds and the Asian Handicap to the API, which returns the 6-feature model's probability that the home team does not lose. It compares that with the probability of a home win or draw implied by the best odds and flags a value bet when the model's is higher. The look follows a teletext football page and is described in [DESIGN.md](DESIGN.md).

| Before: the form opens with each field at its minimum allowed value | After: odds entered (home 1.85, away 4.20, handicap −0.5) and prediction returned |
|---|---|
| ![Prediction form before entering odds](docs/images/frontend/frontend_form_empty.png) | ![Prediction form with entered odds and the result](docs/images/frontend/frontend_form_result.png) |

On a phone (375 px wide) the odds keep their home, draw and away columns, the answer panel moves below the form, and on submit the first invalid field scrolls into view below the sticky header:

| Odds entered | Prediction returned | Out-of-range and empty fields |
|---|---|---|
| <img src="docs/images/frontend/frontend_phone_form.png" alt="Prediction form on a phone with entered odds" width="250"> | <img src="docs/images/frontend/frontend_phone_result.png" alt="Prediction result on a phone" width="250"> | <img src="docs/images/frontend/frontend_phone_error.png" alt="Validation messages on a phone" width="250"> |

The API is documented in [docs/API.md](docs/API.md), covering its endpoints, request and response fields, and Python functions. With the API running, interactive Swagger docs are at `http://localhost:8080/docs`; a standalone copy is in [docs/api/index.html](docs/api/index.html).

The Python code is documented with [MkDocs](https://www.mkdocs.org/) and [mkdocstrings](https://mkdocstrings.github.io/): every function with its description, parameters and source code. To read it, run from the repository root:

```bash
pip install -r requirements-docs.txt
mkdocs serve    # opens at http://127.0.0.1:8000
```

## Dataset

The project uses the **[Club Football Match Data (2000–2025)](https://www.kaggle.com/datasets/adamgbor/club-football-match-data-2000-2025)** dataset by Adam Gábor (MIT license). The warehouse holds matches from the I1 (Serie A), SP1 (La Liga), D1 (Bundesliga), F1 (Ligue 1) and N1 (Eredivisie) leagues played between 1 August 2020 and 30 June 2025.

## ETL pipeline

1. **Extract** — loads the CSV files into the `raw_eloRatings` and `raw_Matches` tables.
2. **Clean** — converts types and fills in missing or invalid values.
3. **Load** — loads 5 dimension tables and the `fact_matches` fact table in a star schema.
4. **Export** — saves the dimensions to `backend/csv/clean/`. The input files in `backend/csv/raw/` are only read.

| Table | Contents |
|---|---|
| `dim_country` | Countries |
| `dim_division` | Leagues |
| `dim_team` | Teams and their current Elo rating |
| `dim_season` | Seasons |
| `dim_date` | Calendar |
| `fact_matches` | Results, match statistics, Elo ratings and bookmaker odds |

```mermaid
erDiagram
    fact_matches }o--|| dim_date : date_id
    fact_matches }o--|| dim_season : season_id
    fact_matches }o--|| dim_division : division_id
    fact_matches }o--|| dim_country : country_id
    fact_matches }o--|| dim_team : "home_team_id, away_team_id"
```

It is a star schema: every dimension is linked directly to `fact_matches`, and dimensions are never linked to each other. `dim_team` is used twice, as the home and the away team.

CHECK constraints limit columns such as `ft_result` (`H`, `D`, `A`), `country_code` and `day_of_week` to their allowed values. They are part of the table definitions in `backend/database/tables/`, and the allowed values are in `backend/common/constants.py`.

#### Upgrading an existing database

Databases created before the `*_key` columns were renamed to `*_id`, the CHECK constraints were added, the schema became a star and the text columns were shortened need these commands once, from `backend`. Run them before the ETL:

```bash
python -m database.migrations.rename_keys_to_ids
python -m database.migrations.to_star_schema
python database/main_dw_db.py                       # recreates the views
python -m database.migrations.add_checks
python -m database.migrations.shrink_text_columns
```

## Statistical analysis

The analysis reads from the `v_matches_enriched` view, which joins the fact table with its dimensions.

- **Descriptive statistics** — minimum, maximum, mean, standard deviation, median and quantiles.
- **Relationships** — Pearson correlation between the half-time and full-time result, linear regression of shots on target and goals, and a correlation matrix saved to `correlation_matrix.xlsx`.
- **Bookmaker odds** — odds distribution, implied probability and bookmaker margin.
- **9 charts** — number of teams per league, cards, Elo rating over time and by league, goal distributions, fouls, and goals versus shots on target.

### Charts

The Elo charts and the shots regression are in the [Preview](#preview).

| Number of teams per league | Share of teams per league |
|---|---|
| ![Number of teams per league: Serie A 30, La Liga 27, Ligue 1 26, Eredivisie 25, Bundesliga 25](docs/images/charts/teams_by_league.png) | ![Share of teams per league](docs/images/charts/teams_share_by_league.png) |

| Goals scored by the home team | Goals scored by the away team |
|---|---|
| ![Histogram of goals scored by the home team](docs/images/charts/goals_home.png) | ![Histogram of goals scored by the away team](docs/images/charts/goals_away.png) |

| Average cards per match | Fouls by league |
|---|---|
| ![Average cards per match: yellow 1.87 home and 2.11 away, red 0.1 each](docs/images/charts/cards.png) | ![Distribution of fouls by league](docs/images/charts/fouls_by_league.png) |

## Machine learning models

Three CatBoost classifiers predict **HomeNoLose**: whether the home team does not lose (home win or draw = 1, away win = 0). The pipeline reads from the `v_matches_ml` view.

| Model | File | Features | CV AUC | Test AUC | Test accuracy | Test F1 |
|---|---|---|---|---|---|---|
| Base | `catboost_base.cbm` | 25: all numerical features (Elo, form, 1X2 and over/under odds, Asian Handicap and the dataset's `C_*` indicators) | 0.740 | 0.716 | 0.715 | 0.807 |
| 10-feature | `catboost_10feat.cbm` | 10 most important features of the base model | 0.739 | 0.716 | 0.709 | 0.802 |
| 6-feature | `catboost_6feat.cbm` | `OddHome`, `OddAway`, `MaxAway`, `HandiSize`, `MaxHome`, `MaxDraw` | 0.741 | 0.716 | 0.712 | 0.804 |

- **Data split**: 80% train, 10% validation, 10% test, stratified by the target (`random_state=42`).
- **Training**: grid search over `iterations` (100, 300, 500), `depth` (4–6) and `learning_rate` (0.03, 0.05, 0.1) with 5-fold cross-validation, optimising AUC.
- **Feature selection**: the 10- and 6-feature sets are the top features by importance in the base model. Dropping 19 features barely changes the scores, so the 6-feature model needs only bookmaker odds and the handicap.
- **Outputs**: models are saved in `backend/ml_exploratory_analysis/models/`. Metrics, best hyperparameters and feature importance charts go to `backend/ml_exploratory_analysis/results/`.

The feature lists are defined in `backend/common/constants.py` (`FEATURE_COLUMNS_BASE`, `FEATURE_COLUMNS_10`, `FEATURE_COLUMNS_6`).

### Feature importance

Bookmaker odds dominate all three models.

| 6-feature model (used by the API) | 10-feature model |
|---|---|
| ![Feature importance of the 6-feature model](docs/images/ml/feature_importance_6feat.png) | ![Feature importance of the 10-feature model](docs/images/ml/feature_importance_10feat.png) |

<details>
<summary>Base model (25 features)</summary>

![Feature importance of the base model](docs/images/ml/feature_importance_base.png)

</details>

### Confusion matrix

Base model on the 863 test matches. It finds 513 of the 591 matches the home team did not lose, but only 104 of the 272 away wins. Its accuracy is 71.5%; always predicting "home no lose" would give 68.5%.

![Confusion matrix of the base model on the test set](docs/images/ml/confusion_matrix.png)

### Training curves

![CatBoost training curves: log loss and validation AUC per iteration for the 6-feature and base models](docs/images/ml/training_curves.png)

- **6-feature model**: train and validation log loss stay together, so the model does not overfit. Validation AUC peaks at 0.755 around iteration 19 and settles at 0.751 after 100 iterations.
- **Base model**: after about 50 iterations, train log loss keeps falling while validation log loss stops improving, and from about iteration 170 it rises. The model is memorising the training data. Validation AUC holds around 0.75 until iteration 150, then drops to 0.739 by iteration 300. Fewer iterations or early stopping would likely help it.

The curves come from CatBoost's training logs in `catboost_info/`. CatBoost writes this folder in the directory the training was started from, and each run overwrites it:

| Folder | Model |
|---|---|
| `backend/catboost_info/` | 6-feature model |
| `backend/ml_exploratory_analysis/catboost_info/` | Base model |

There is no log for the 10-feature model, because a later run overwrote it. Each folder holds per-iteration metrics (`learn_error.tsv`, `test_error.tsv`), the run's settings (`catboost_training.json`) and TensorBoard event files. To redraw the chart after retraining, run `python ml_exploratory_analysis/plot_training_curves.py` from `backend`.

## Requirements

- Python 3.14 (3.15 is not supported yet, because CatBoost has no build for it)
- Node 26 and pnpm (only to run the frontend without Docker)
- Docker with Docker Compose (for the MySQL database)
- The dataset files saved as:
  - `backend/csv/raw/raw_Matches.csv` — matches; columns as in the `raw_Matches` table (`backend/database/tables/raw/raw_matches.py`), including the leading `id` column,
  - `backend/csv/raw/raw_eloRatings.csv` — Elo ratings with the `date`, `club`, `country` and `elo` columns.

## Getting started

### 1. Configuration

Clone the repository and create a `.env` file from the example in its root directory, then set `YOUR_PASSWORD`:

```bash
git clone https://github.com/tomson218/football-analytics.git
cd football-analytics
cp .env.example .env
```

`.env.example` lists every variable with a short description. `.env` is in `.gitignore`, so the password stays on your machine.

### 2. Database

```bash
docker compose up -d
docker compose ps    # wait until the db service is "healthy"
```

MySQL is available at `127.0.0.1:3307`. A second, empty MySQL for the integration tests (`test-db`) starts at `127.0.0.1:3308`; it keeps its data in memory, so it is empty after every restart.

### 3. Python environment

```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Data warehouse and ETL

```bash
python database/main_dw_db.py           # schema: tables and views
python database/etl/etl_raw_to_dw.py    # ETL: CSV -> warehouse
```

### 5. Statistical analysis

```bash
python -m statistical_analysis.run_stats              # descriptive statistics and correlation matrix
python -m statistical_analysis.stats.run_odds_stats   # odds analysis
python -m statistical_analysis.visualisation_data     # 9 charts
```

### 6. Machine learning models

```bash
python ml_exploratory_analysis/prepare_data.py      # export v_matches_ml to data/matches_cleaned.csv
python ml_exploratory_analysis/data_processing.py   # build the HomeNoLose target
python ml_exploratory_analysis/train_models.py      # train and save the 3 models
python ml_exploratory_analysis/testing.py           # evaluate the base model on the test set
```

Training runs a grid search for each model, so it takes a few minutes. `testing.py` also saves a confusion matrix and sample predictions to `results/`.

Steps 3–6 can also be run with the scripts in the `backend` directory: `scripts/sh/run_etl.sh`, `scripts/sh/run_stats.sh` and `scripts/sh/run_ml.sh` (Linux/macOS) or `scripts\bat\run_etl.bat`, `scripts\bat\run_stats.bat` and `scripts\bat\run_ml.bat` (Windows).

## Tests

| Side | Type | Tool | Tests | What they check | Needs |
|---|---|---|---:|---|---|
| Backend | Unit | pytest | 351 | ETL steps, cleaning, SQL of tables and views, statistics, ML, API | nothing |
| Backend | Integration | pytest | 6 | schema and ETL on a real MySQL, `/predict/data-stats` on its data | `test-db` service |
| Frontend | Unit | Vitest | 59 | components, hooks and helpers in jsdom, with a mocked API | nothing |
| Frontend | End-to-end | Playwright | 6 | the prediction form in Chromium, from input to result, with the real API; the layout on a small phone | backend dependencies, Chromium |

The counts include every case of a parametrized test. All four run in CI on every pull request.

### Backend

From `backend`, with `pip install -r requirements-dev.txt`:

```bash
python -m pytest                   # unit tests
python -m pytest -m integration    # integration tests
```

The unit tests need neither the database nor the dataset. The integration tests need the `test-db` service (`docker compose up -d test-db`, or the whole `docker compose up -d`): they create the schema in `football_dw_test` on `127.0.0.1:3308`, run the ETL on the small CSV files in `tests/integration/data/` and call the API endpoints that read the database. They use `YOUR_USER` and `YOUR_PASSWORD` from `.env`, and never touch `football_dw` or the files in `csv/`.

### Frontend

From `frontend`:

```bash
pnpm test                               # unit tests
pnpm exec playwright install chromium   # once, for the end-to-end tests
pnpm test:e2e                           # end-to-end tests
```

The end-to-end tests need the backend dependencies (for example the activated venv). Playwright starts the API (`:8080`) and the Vite dev server (`:5173`), or reuses them when `docker compose up` already runs. They need no database.

## CI/CD

GitHub Actions runs two workflows from `.github/workflows/`:

- **CI** (`ci.yml`), on every pull request: the backend unit tests, the integration tests against a MySQL service container, `ruff` (docstrings and cyclomatic complexity), `mkdocs build --strict`, a check that `docs/api/` and `frontend/src/api/generated/` are up to date, then Prettier, ESLint (no warnings), Vitest and the frontend build, and the Playwright end-to-end tests. It also builds both production Docker images.
- **CD** (`cd.yml`), on a push to `main` or a `v*` tag: runs CI, then pushes the production images to the GitHub Container Registry:
  - `ghcr.io/tomson218/football-analytics-backend`: the API without auto-reload, on port 8080.
  - `ghcr.io/tomson218/football-analytics-frontend`: the built app served by nginx, on port 80.

  `main` is tagged `latest` and `sha-<commit>`, and a tag `v1.2.3` is published as `1.2.3` and `1.2`.

Vite writes the API address into the frontend bundle at build time. Set it in the repository variable `VITE_API_URL` (Settings → Secrets and variables → Actions → Variables); without it, the image calls `http://localhost:8080`. The backend container needs the same database variables as in `.env`, and `CORS_ORIGIN` set to the frontend's address.

`docker compose` builds the `development` stage of the same Dockerfiles, so local development is unchanged.

## Project structure

```
football-analytics/
├── backend/
│   ├── common/                  # Configuration constants
│   ├── csv/                     # Input files and CSV exports
│   ├── database/
│   │   ├── etl/                 # ETL pipeline
│   │   ├── tables/              # Table definitions
│   │   └── views/               # SQL views
│   ├── ml_exploratory_analysis/
│   │   ├── models/              # Trained CatBoost models (.cbm)
│   │   └── results/             # Metrics and model comparison
│   ├── scripts/                 # Run scripts
│   ├── statistical_analysis/    # Statistics and charts
│   └── requirements.txt
├── docs/images/                 # README images: charts/, frontend/ and ml/
├── docker-compose.yaml
├── LICENSE
└── README.md
```

## Roadmap

- [x] **ETL**: load the Kaggle CSV files into raw tables, clean them and fill the warehouse
- [x] **Data warehouse**: MySQL star schema with five dimensions, `fact_matches` and views
- [x] **Statistical analysis**: statistics and charts of results, odds and Elo ratings
- [x] **Machine learning**: CatBoost models that predict whether the home team avoids defeat
- [x] **Frontend**: React app that sends odds to the API and shows the prediction
- [x] **Unit tests**: pytest for the backend, Vitest for the frontend
- [x] **Integration tests**: the ETL and the API against a real MySQL database
- [x] **End-to-end tests**: the prediction form in a browser, from input to result
- [x] **Docker**: `docker compose` for the database, API and web app
- [x] **CI/CD**: GitHub Actions checks every pull request and publishes the images

## License

The code is released under the [MIT](LICENSE) license. The [Club Football Match Data (2000–2025)](https://www.kaggle.com/datasets/adamgbor/club-football-match-data-2000-2025) dataset is the work of Adam Gábor and is also released under the MIT license.
