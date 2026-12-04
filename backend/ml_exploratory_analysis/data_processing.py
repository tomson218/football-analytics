"""
data_processing.py — Create HomeNoLose target variable from cleaned match data.
Reads data/matches_cleaned.csv and creates the binary target variable:
HomeNoLose = (FTResult == 'H') | (FTResult == 'D') → 1 or 0.

CatBoost does not require feature scaling, so no scaler is used.
The training script reads matches_cleaned.csv directly.

Export: data/y_binary.csv
"""
from dataset import load_matches
from common.constants import DRAW, FEATURE_COLUMNS_BASE, HOME_WIN, TARGET_CSV_PATH


def is_home_win(match_results):
    """Return a mask of the home wins.

    Args:
        match_results: Full-time results (H, D, A).
    """
    return match_results == HOME_WIN


def is_draw(match_results):
    """Return a mask of the draws.

    Args:
        match_results: Full-time results (H, D, A).
    """
    return match_results == DRAW


def is_home_unbeaten(match_results):
    """Return a mask of the matches the home team did not lose.

    Args:
        match_results: Full-time results (H, D, A).
    """
    return is_home_win(match_results) | is_draw(match_results)


def load_matches_with_log():
    """Load the matches and print how many were loaded."""
    matches = load_matches()
    print(f"Loaded {len(matches)} matches from matches_cleaned.csv")
    return matches


def require_feature_columns(matches):
    """Raise an error when a feature column is missing.

    Args:
        matches: Matches.
    """
    missing_columns = set(FEATURE_COLUMNS_BASE) - set(matches.columns)
    if missing_columns:
        raise ValueError(f"Missing columns in matches_cleaned.csv: {missing_columns}")


def build_target(match_results):
    """Return HomeNoLose (home win or draw) as a 0/1 column.

    Args:
        match_results: Full-time results (H, D, A).
    """
    return is_home_unbeaten(match_results).astype(int).to_frame("HomeNoLose")


def print_distribution(target):
    """Print how many matches belong to each class.

    Args:
        target: DataFrame with the HomeNoLose column.
    """
    print("\nClass distribution:")
    print(target["HomeNoLose"].value_counts())


def print_saved_files():
    """Print where the target was saved."""
    print("\nData saved:")
    print(f"  -> {TARGET_CSV_PATH}")
    print("  (No scaler needed — CatBoost works with raw data)")


def main():
    """Create and save the target variable."""
    matches = load_matches_with_log()
    require_feature_columns(matches)
    target = build_target(matches['FTResult'])
    target.to_csv(TARGET_CSV_PATH, index=False)
    print_distribution(target)
    print_saved_files()


if __name__ == "__main__":
    main()
