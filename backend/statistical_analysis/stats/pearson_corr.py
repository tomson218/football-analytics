"""
pearson_corr.py — Pearson correlation between HT and FT result.
Encoding: H=1, D=0, A=-1.
"""
import pandas as pd
from scipy.stats import pearsonr
from common.constants import RESULT_CODES


def encode_results(match_results):
    """Convert match results to numbers: H=1, D=0, A=-1.

    Args:
        match_results: Match results (H, D, A).
    """
    return [RESULT_CODES[match_result] for match_result in match_results]


def pearson_correlation(matches: pd.DataFrame):
    """
    Calculates Pearson correlation coefficient between half-time result
    (HTResult) and full-time result (FTResult).
    Encoding: H=1, D=0, A=-1.

    Args:
        matches: Matches.
    """
    correlation, p_value = pearsonr(encode_results(matches["HTResult"]), encode_results(matches["FTResult"]))
    return correlation, p_value
