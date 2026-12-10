"""
run_stats.py — Print the descriptive statistics and save the correlation matrix.
"""
from .data_loaders import load_matches_with_log
from .stats import calculate_values, pearson_correlation, linear_regression, correlation_matrix

MATRIX_PATH = "./correlation_matrix.xlsx"


def descriptive_stats_all():
    """Load the matches from the database and print all statistics."""
    matches = load_matches_with_log()

    print("=== DESCRIPTIVE STATISTICS ===")
    print(calculate_values(matches).round(4))
    print()

    correlation, p_value = pearson_correlation(matches)
    print(f"Correlation coefficient r (HT result influence on final match result) = {correlation:.4f}")
    print(f"P-value = {p_value:.4f}\n")

    slope, intercept = linear_regression(matches)
    print(f"Regression formula: Y = {slope:.4f} * X + {intercept:.4f}\n")

    correlations = correlation_matrix(matches)
    print("=== CORRELATION MATRIX ===")
    print(correlations.round(4))
    correlations.to_excel(MATRIX_PATH, sheet_name='Correlations', float_format="%.4f")
    print(f"\nCorrelation matrix saved to Excel file: {MATRIX_PATH}")


if __name__ == '__main__':
    descriptive_stats_all()
