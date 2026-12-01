"""
run_stats.py — Entry point for descriptive statistics.
Loads data from DB and runs all statistical functions.
"""
from .data_loaders import load_matches_with_log
from .stats import calculate_values, pearson_correlation, linear_regression, correlation_matrix

MATRIX_PATH = "./correlation_matrix.xlsx"


def print_descriptive_statistics(df):
    """Print the descriptive statistics of all numeric columns.

    Args:
        df: Matches.
    """
    print("=== DESCRIPTIVE STATISTICS ===")
    print(calculate_values(df).round(4))
    print()


def print_pearson_correlation(df):
    """Print the correlation between the half-time and full-time result.

    Args:
        df: Matches.
    """
    r, p_value = pearson_correlation(df)
    print(f"Correlation coefficient r (HT result influence on final match result) = {r:.4f}")
    print(f"P-value = {p_value:.4f}\n")


def print_linear_regression(df):
    """Print the regression of goals on shots on target.

    Args:
        df: Matches.
    """
    a, b = linear_regression(df)
    print(f"Regression formula: Y = {a:.4f} * X + {b:.4f}\n")


def print_correlation_matrix(matrix):
    """Print the correlation matrix.

    Args:
        matrix: Correlation matrix.
    """
    print("=== CORRELATION MATRIX ===")
    print(matrix.round(4))


def save_correlation_matrix(matrix):
    """Save the correlation matrix to an Excel file.

    Args:
        matrix: Correlation matrix.
    """
    matrix.to_excel(MATRIX_PATH, sheet_name='Correlations', float_format="%.4f")
    print(f"\nCorrelation matrix saved to Excel file: {MATRIX_PATH}")


def report_correlation_matrix(df):
    """Print and save the correlation matrix.

    Args:
        df: Matches.
    """
    matrix = correlation_matrix(df)
    print_correlation_matrix(matrix)
    save_correlation_matrix(matrix)


def descriptive_stats_all():
    """Loads data from DB and prints all descriptive statistics."""
    df = load_matches_with_log()
    print_descriptive_statistics(df)
    print_pearson_correlation(df)
    print_linear_regression(df)
    report_correlation_matrix(df)


if __name__ == '__main__':
    descriptive_stats_all()
