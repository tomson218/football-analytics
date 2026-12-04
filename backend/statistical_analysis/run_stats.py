"""
run_stats.py — Entry point for descriptive statistics.
Loads data from DB and runs all statistical functions.
"""
from .data_loaders import load_matches_with_log
from .stats import calculate_values, pearson_correlation, linear_regression, correlation_matrix

MATRIX_PATH = "./correlation_matrix.xlsx"


def print_descriptive_statistics(matches):
    """Print the descriptive statistics of all numeric columns.

    Args:
        matches: Matches.
    """
    print("=== DESCRIPTIVE STATISTICS ===")
    print(calculate_values(matches).round(4))
    print()


def print_pearson_correlation(matches):
    """Print the correlation between the half-time and full-time result.

    Args:
        matches: Matches.
    """
    correlation, p_value = pearson_correlation(matches)
    print(f"Correlation coefficient r (HT result influence on final match result) = {correlation:.4f}")
    print(f"P-value = {p_value:.4f}\n")


def print_linear_regression(matches):
    """Print the regression of goals on shots on target.

    Args:
        matches: Matches.
    """
    slope, intercept = linear_regression(matches)
    print(f"Regression formula: Y = {slope:.4f} * X + {intercept:.4f}\n")


def print_correlation_matrix(correlations):
    """Print the correlation matrix.

    Args:
        correlations: Correlation matrix.
    """
    print("=== CORRELATION MATRIX ===")
    print(correlations.round(4))


def save_correlation_matrix(correlations):
    """Save the correlation matrix to an Excel file.

    Args:
        correlations: Correlation matrix.
    """
    correlations.to_excel(MATRIX_PATH, sheet_name='Correlations', float_format="%.4f")
    print(f"\nCorrelation matrix saved to Excel file: {MATRIX_PATH}")


def report_correlation_matrix(matches):
    """Print and save the correlation matrix.

    Args:
        matches: Matches.
    """
    correlations = correlation_matrix(matches)
    print_correlation_matrix(correlations)
    save_correlation_matrix(correlations)


def descriptive_stats_all():
    """Loads data from DB and prints all descriptive statistics."""
    matches = load_matches_with_log()
    print_descriptive_statistics(matches)
    print_pearson_correlation(matches)
    print_linear_regression(matches)
    report_correlation_matrix(matches)


if __name__ == '__main__':
    descriptive_stats_all()
