"""Focused tests for folded Poisson score markets."""

from __future__ import annotations

import math

import numpy as np

from models.pipeline.prediction.score_matrix import btts_probability
from models.pipeline.prediction.score_matrix import derive_goal_markets
from models.pipeline.prediction.score_matrix import exact_score_probabilities
from models.pipeline.prediction.score_matrix import fold_score_matrix
from models.pipeline.prediction.score_matrix import full_score_matrix
from models.pipeline.prediction.score_matrix import goal_markets_from_matrix
from models.pipeline.prediction.score_matrix import result_probabilities
from models.pipeline.prediction.score_matrix import score_matrix_from_lambdas
from models.pipeline.prediction.score_matrix import total_goal_buckets


def test_score_matrix_folds_tail_and_normalizes() -> None:
    matrix = score_matrix_from_lambdas(1.7, 1.2, max_goals=5)

    assert matrix.shape == (6, 6)
    assert np.isclose(matrix.sum(), 1.0)
    assert np.all(matrix >= 0.0)

    explicit_home = sum(
        np.exp(-1.7) * (1.7 ** goals) / math.factorial(goals)
        for goals in range(5))
    assert np.isclose(matrix[-1, :].sum(), 1.0 - explicit_home)


def test_goal_markets_are_consistent_with_total_poisson() -> None:
    matrix = score_matrix_from_lambdas(1.4, 0.9)
    markets = derive_goal_markets(matrix, 1.4, 0.9)
    buckets = markets["total_buckets"]

    assert np.isclose(sum(buckets.values()), 1.0)
    assert np.isclose(
        markets["under_25"],
        buckets["0"] + buckets["1"] + buckets["2"])
    assert np.isclose(
        markets["over_25"] + markets["under_25"], 1.0)


def test_exact_scores_use_folded_5_plus_names() -> None:
    matrix = score_matrix_from_lambdas(2.0, 1.0)
    exact = exact_score_probabilities(matrix)

    assert len(exact) == 36
    assert "0:0" in exact
    assert "5+:5+" in exact
    assert np.isclose(sum(exact.values()), 1.0)


def test_full_matrix_sums_to_one_and_splits_low_scoring_draw() -> None:
    matrix = full_score_matrix(0.8, 0.8)

    assert matrix.shape == (11, 11)
    assert np.isclose(matrix.sum(), 1.0)
    assert np.all(matrix >= 0.0)
    home, draw, away = result_probabilities(matrix)
    assert np.isclose(home + draw + away, 1.0)
    assert np.isclose(home, away)
    # Niezależny Poisson 0.8/0.8 daje remis około 0.353.
    assert np.isclose(draw, 0.3533, atol=1e-4)
    expected_btts = 1.0 - 2.0 * math.exp(-0.8) + math.exp(-1.6)
    assert np.isclose(btts_probability(matrix), expected_btts, atol=1e-6)


def test_result_probabilities_use_home_rows_and_away_columns() -> None:
    matrix = np.array([[0.10, 0.20], [0.30, 0.40]])

    home, draw, away = result_probabilities(matrix)

    assert np.isclose(home, 0.30)
    assert np.isclose(draw, 0.50)
    assert np.isclose(away, 0.20)
    assert np.isclose(btts_probability(matrix), 0.40)


def test_folded_full_matrix_matches_independent_poisson() -> None:
    folded = fold_score_matrix(full_score_matrix(1.7, 1.2))
    reference = score_matrix_from_lambdas(1.7, 1.2, max_goals=5)

    assert folded.shape == (6, 6)
    assert np.isclose(folded.sum(), 1.0)
    # Różnica to masa powyżej 10 goli, odcięta w pełnej macierzy.
    assert np.allclose(folded, reference, atol=1e-6)


def test_total_goal_buckets_keep_five_and_fold_six_plus() -> None:
    matrix = np.zeros((7, 7))
    matrix[5, 0] = 0.4
    matrix[6, 0] = 0.6

    buckets = total_goal_buckets(matrix)

    assert np.isclose(buckets["5"], 0.4)
    assert np.isclose(buckets["6+"], 0.6)
    assert np.isclose(sum(buckets.values()), 1.0)


def test_goal_markets_from_matrix_read_totals_from_that_matrix() -> None:
    matrix = full_score_matrix(1.4, 0.9)
    markets = goal_markets_from_matrix(matrix)
    buckets = markets["total_buckets"]
    reference = derive_goal_markets(matrix, 1.4, 0.9)

    assert np.isclose(sum(buckets.values()), 1.0)
    assert np.isclose(
        markets["under_25"],
        buckets["0"] + buckets["1"] + buckets["2"])
    assert np.isclose(
        markets["over_25"] + markets["under_25"], 1.0)
    assert np.isclose(markets["over_25"], reference["over_25"], atol=1e-6)
