"""
run_odds_stats.py — Print the odds statistics.
"""
from ..data_loaders import load_matches_with_log
from .odds_distribution import odds_distribution
from .implied_probability import odds_implied_probability


def run_odds_stats():
    """Load the matches and print the odds distribution and the implied probabilities."""
    matches = load_matches_with_log()

    print("=== ODDS DISTRIBUTION ===")
    print(odds_distribution(matches).round(4))
    print()

    print("=== IMPLIED PROBABILITY ===")
    print(odds_implied_probability(matches).round(4))


if __name__ == '__main__':
    run_odds_stats()
