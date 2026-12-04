---
name: retrain-models
description: Retrain the three CatBoost models and update their metrics in the documentation. Overwrites the saved models and results.
disable-model-invocation: true
---

# Retrain the models

Training overwrites `models/`, `results/` and the training logs in `catboost_info/`.

1. **Save the current state**: `git status` must be clean for `backend/ml_exploratory_analysis/` and `backend/catboost_info/`, so the old models can be restored.
2. From `backend/`, with the virtual environment active and the database running:

   ```bash
   python ml_exploratory_analysis/prepare_data.py
   python ml_exploratory_analysis/data_processing.py
   python ml_exploratory_analysis/train_models.py    # takes several minutes
   python ml_exploratory_analysis/testing.py
   ```

3. **Check for leakage**: the test AUC printed by `testing.py` must equal the base model's test AUC in `results/model_comparison.json`. A different value means the test set changed and contains training matches.
4. **Compare** the new metrics with the old ones (`git diff` on `model_comparison.json`). Report both. Treat a sudden large improvement as a probable leak, not a success.
5. **Feature lists**: `FEATURE_COLUMNS_10` and `FEATURE_COLUMNS_6` are fixed in `constants.py`. If the base model's most important features changed, ask the user before changing them.
6. **Update the documentation**: copy the new charts from `results/` to `docs/images/ml/`, and update the confusion matrix text, the metrics table and the training curves text in `README.md`, and the AUC in `frontend/src/components/prediction/FormHeader.tsx`. Redraw the curves with `python ml_exploratory_analysis/plot_training_curves.py`. Training writes every log to `backend/catboost_info/`, so only the last model's log is kept: say so if the base model's curve is out of date.
7. Restart the API: it keeps the old model in memory.
