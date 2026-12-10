"""
data_processing.py — Create the HomeNoLose target from matches_cleaned.csv.

HomeNoLose = 1 if the home team won or drew, 0 if the away team won.
CatBoost doesn't need scaled features, so there is no scaler here.

Export: data/y_binary.csv
"""
from dataset import load_matches
from common.constants import DRAW, FEATURE_COLUMNS_BASE, HOME_WIN, TARGET_CSV_PATH


def build_target(results):
    """Turn the full-time results (H/D/A) into the HomeNoLose column (1/0)."""
    home_no_lose = results.isin([HOME_WIN, DRAW])
    return home_no_lose.astype(int).to_frame("HomeNoLose")


def check_columns(matches):
    """Stop with an error if a feature column is missing in the data."""
    missing = set(FEATURE_COLUMNS_BASE) - set(matches.columns)
    if missing:
        raise ValueError(f"Missing columns in matches_cleaned.csv: {missing}")


def main():
    matches = load_matches()
    print(f"Loaded {len(matches)} matches from matches_cleaned.csv")
    check_columns(matches)

    target = build_target(matches['FTResult'])
    target.to_csv(TARGET_CSV_PATH, index=False)

    print("\nClass distribution:")
    print(target["HomeNoLose"].value_counts())
    print(f"\nTarget saved to {TARGET_CSV_PATH}")


if __name__ == "__main__":
    main()
