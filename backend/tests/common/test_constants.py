"""
test_constants.py — Tests of the constants (common).
"""
from common import constants


def test_every_league_has_a_country_and_a_name():
    result = (
        set(constants.DIVISION_TO_COUNTRY),
        set(constants.LEAGUE_NAMES),
    )
    expected = (
        set(constants.TOP_LEAGUES),
        set(constants.TOP_LEAGUES),
    )

    assert result == expected


def test_every_league_country_is_allowed_by_the_checks():
    result = (
        set(constants.DIVISION_TO_COUNTRY.values()) <= set(constants.COUNTRY_CODES),
        constants.DEFAULT_COUNTRY in constants.COUNTRY_CODES,
    )
    expected = (
        True,
        True,
    )

    assert result == expected


def test_small_models_use_only_features_of_the_base_model():
    result = (
        set(constants.FEATURE_COLUMNS_10) <= set(constants.FEATURE_COLUMNS_BASE),
        set(constants.FEATURE_COLUMNS_6) <= set(constants.FEATURE_COLUMNS_10),
    )
    expected = (
        True,
        True,
    )

    assert result == expected


def test_feature_lists_have_the_expected_size_and_no_duplicates():
    feature_lists = (constants.FEATURE_COLUMNS_BASE, constants.FEATURE_COLUMNS_10, constants.FEATURE_COLUMNS_6)

    result = [(len(feature_list), len(set(feature_list))) for feature_list in feature_lists]
    expected = [(25, 25), (10, 10), (6, 6)]

    assert result == expected


def test_order_of_the_production_features_matches_the_trained_model():
    result = constants.FEATURE_COLUMNS_6
    expected = ['OddHome', 'OddAway', 'MaxAway', 'HandiSize', 'MaxHome', 'MaxDraw']

    assert result == expected


def test_no_result_of_the_match_is_used_as_a_feature():
    outcome_columns = {'FTHome', 'FTAway', 'FTResult', 'HTHome', 'HTAway', 'HTResult', *constants.MATCH_STATS_COLUMNS}

    result = outcome_columns.isdisjoint(constants.FEATURE_COLUMNS_BASE)
    expected = True

    assert result is expected
