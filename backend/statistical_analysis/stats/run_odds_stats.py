"""
run_odds_stats.py — Entry point for odds statistics.
"""
from ..data_loaders import load_matches_with_log
from .odds_distribution import odds_distribution
from .implied_probability import odds_implied_probability


def print_odds_distribution(df):
    """Print the distribution of the bookmaker odds.

    Args:
        df: Matches.
    """
    print("=== ODDS DISTRIBUTION ===")
    print(odds_distribution(df).round(4))
    print()


def print_implied_probability(df):
    """Print the mean implied probabilities and the bookmaker margin.

    Args:
        df: Matches.
    """
    print("=== IMPLIED PROBABILITY ===")
    print(odds_implied_probability(df).round(4))


def run_odds_stats():
    """Loads data from DB and prints odds statistics."""
    df = load_matches_with_log()
    print_odds_distribution(df)
    print_implied_probability(df)


if __name__ == '__main__':
    run_odds_stats()
