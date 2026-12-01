# Python code documentation

Every function of the backend with its description and parameters, generated from the docstrings.
The HTTP endpoints are described in [API.md](../API.md).

| Page | Folder | Files | Functions |
|---|---|---|---|
| [API](api.md) | `backend/api/` | 7 | 27 |
| [Shared code](common.md) | `backend/common/` | 3 | 21 |
| [Data warehouse and ETL](database.md) | `backend/database/` | 25 | 100 |
| [Machine learning](ml_exploratory_analysis.md) | `backend/ml_exploratory_analysis/` | 7 | 92 |
| [Statistical analysis](statistical_analysis.md) | `backend/statistical_analysis/` | 22 | 61 |

To regenerate, run `python -m common.export_code_docs` from `backend`.
