"""
test_charts.py — Tests of the charts (statistics).
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import pytest
from statistical_analysis import charts
from statistical_analysis.charts.bar_chart_cards import average_cards
from statistical_analysis.charts.elo_time_series import select_clubs
from statistical_analysis.charts.league_data import home_away_values_per_league, league_labels, teams_per_league

MATCHES = pd.DataFrame({
    'Division': ['I1', 'I1', 'D1'],
    'HomeTeam': ['Inter', 'Roma', 'Bremen'],
    'AwayTeam': ['Roma', 'Inter', 'Mainz'],
    'HomeElo': [1900, 1800, 1600], 'AwayElo': [1800, 1900, 1500],
    'HomeFouls': [10, 12, 14], 'AwayFouls': [11, 13, 15],
    'HomeYellow': [1, 2, 3], 'AwayYellow': [2, 2, 2], 'HomeRed': [0, 0, 1], 'AwayRed': [0, 0, 0],
    'FTHome': [1, 2, 3], 'FTAway': [0, 1, 1], 'HomeTarget': [3, 5, 7], 'AwayTarget': [2, 3, 4],
})


def test_league_labels_fall_back_to_the_code():
    result = league_labels(['I1', 'XX'])
    expected = ['Serie A', 'XX']

    assert result == expected


def test_teams_per_league_counts_each_team_once():
    result = teams_per_league(MATCHES)
    expected = (['Serie A', 'Bundesliga'], [2, 2])

    assert result == expected


def test_home_away_values_per_league_combines_both_sides():
    league_names, values_by_league = home_away_values_per_league(MATCHES, 'HomeElo', 'AwayElo')

    result = (
        league_names,
        values_by_league,
    )
    expected = (
        ['Serie A', 'Bundesliga'],
        [[1900, 1800, 1800, 1900], [1600, 1500]],
    )

    assert result == expected


def test_average_cards_follow_the_order_of_the_bars():
    result = average_cards(MATCHES)
    expected = [2, 2, 0.33, 0]

    assert result == expected


def test_select_clubs_keeps_only_the_charted_clubs_in_date_order():
    elo_ratings = pd.DataFrame({'club': ['Ajax', 'Mainz', 'Ajax'], 'MatchDate': ['2024-02-01', '2024-01-01', '2024-01-01'], 'elo': [1, 2, 3]})

    result = select_clubs(elo_ratings)['elo'].tolist()
    expected = [3, 1]

    assert result == expected


@pytest.mark.parametrize('draw_chart', [
    charts.pie_chart, charts.bar_chart, charts.bar_chart_cards_global, charts.box_plot, charts.violin_plot, charts.scatter_plot,
    lambda matches: charts.goals_histogram(matches, 'FTHome', 'home'),
])
def test_chart_is_drawn_and_shown(draw_chart, monkeypatch):
    shown_titles = []
    monkeypatch.setattr(plt, 'show', lambda: shown_titles.append(plt.gcf().axes[0].get_title()))

    draw_chart(MATCHES)
    plt.close('all')

    result = (
        len(shown_titles),
        bool(shown_titles[0]),
    )
    expected = (
        1,
        True,
    )

    assert result == expected
