"""
run_odds_stats.py — Entry point for odds statistics.
"""
from ..data_loaders import load_matches_with_log
from .odds_distribution import odds_distribution
from .implied_probability import odds_implied_probability


def print_odds_distribution(matches):
    """Print the distribution of the bookmaker odds.

    Args:
        matches: Matches.
    """
    print("=== ODDS DISTRIBUTION ===")
    print(odds_distribution(matches).round(4))
    print()


def print_implied_probability(matches):
    """Print the mean implied probabilities and the bookmaker margin.

    Args:
        matches: Matches.
    """
    print("=== IMPLIED PROBABILITY ===")
    print(odds_implied_probability(matches).round(4))


def run_odds_stats():
    """Loads data from DB and prints odds statistics."""
    matches = load_matches_with_log()
    print_odds_distribution(matches)
    print_implied_probability(matches)


if __name__ == '__main__':
    run_odds_stats()
