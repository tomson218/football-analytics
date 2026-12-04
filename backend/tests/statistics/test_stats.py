"""
test_stats.py — Tests of the stats (statistics).
"""
import pandas as pd
import pytest
from statistical_analysis.stats.correlation_matrix import correlation_matrix
from statistical_analysis.stats.descriptive_values import calculate_values
from statistical_analysis.stats.implied_probability import odds_implied_probability
from statistical_analysis.stats.linear_regression import linear_regression
from statistical_analysis.stats.odds_distribution import odds_distribution
from statistical_analysis.stats.pearson_corr import encode_results, pearson_correlation


def test_encode_results():
    result = encode_results(['H', 'D', 'A'])
    expected = [1, 0, -1]

    assert result == expected


def test_equal_half_time_and_full_time_results_are_fully_correlated():
    matches = pd.DataFrame({'HTResult': ['H', 'D', 'A'], 'FTResult': ['H', 'D', 'A']})

    result = pearson_correlation(matches)[0]
    expected = pytest.approx(1)

    assert result == expected


def test_opposite_results_are_negatively_correlated():
    matches = pd.DataFrame({'HTResult': ['H', 'D', 'A'], 'FTResult': ['A', 'D', 'H']})

    result = pearson_correlation(matches)[0]
    expected = pytest.approx(-1)

    assert result == expected


def test_linear_regression_finds_the_line_through_home_and_away_matches():
    matches = pd.DataFrame({'HomeTarget': [2, 4], 'FTHome': [2, 3], 'AwayTarget': [6, 8], 'FTAway': [4, 5]})

    slope, intercept = linear_regression(matches)

    result = (slope, intercept)
    expected = (pytest.approx(0.5), pytest.approx(1))

    assert result == expected


def test_implied_probabilities_include_the_bookmaker_margin():
    matches = pd.DataFrame({'OddHome': [2.0], 'OddDraw': [4.0], 'OddAway': [2.5]})

    means = odds_implied_probability(matches)['Mean Implied Prob']

    result = (
        means['Implied_OddHome'],
        means['Total_Margin'],
    )
    expected = (
        0.5,
        pytest.approx(0.5 + 0.25 + 0.4),
    )

    assert result == expected


def test_implied_probability_ignores_odds_equal_to_zero():
    matches = pd.DataFrame({'OddHome': [2.0, 0.0], 'OddDraw': [4.0, 4.0], 'OddAway': [4.0, 4.0]})

    result = odds_implied_probability(matches)['Mean Implied Prob']['Implied_OddHome']
    expected = 0.5

    assert result == expected


def test_odds_distribution():
    odds_columns = ['OddHome', 'OddDraw', 'OddAway', 'MaxHome', 'MaxDraw', 'MaxAway']
    distribution = odds_distribution(pd.DataFrame({column: [1.0, 2.0, 6.0] for column in odds_columns}))

    result = (
        distribution.index.tolist(),
        distribution.loc['OddHome', ['Minimum', 'Maximum', 'Mean', 'Median']].tolist(),
    )
    expected = (
        odds_columns,
        [1, 6, 3, 2],
    )

    assert result == expected


def test_descriptive_values_skip_text_columns():
    statistics = calculate_values(pd.DataFrame({'goals': [0, 1, 2, 3, 4], 'team': list('abcde')}))

    result = (
        statistics.index.tolist(),
        statistics.loc['goals', 'Median'],
        statistics.loc['goals', 'Quartile Q3'],
    )
    expected = (
        ['goals'],
        2,
        3,
    )

    assert result == expected


def test_correlation_matrix_uses_only_numbers():
    correlations = correlation_matrix(pd.DataFrame({'shots': [1, 2, 3], 'goals': [2, 4, 6], 'team': list('abc')}))

    result = (
        correlations.columns.tolist(),
        correlations.loc['shots', 'goals'],
    )
    expected = (
        ['shots', 'goals'],
        pytest.approx(1),
    )

    assert result == expected
