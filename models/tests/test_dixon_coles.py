"""Dixon-Coles tau, matrix adjustment and rho grid fit."""

from __future__ import annotations

import math

import numpy as np
import pytest

from models.pipeline.prediction.dixon_coles import apply_dixon_coles
from models.pipeline.prediction.dixon_coles import dc_tau
from models.pipeline.prediction.dixon_coles import fit_rho
from models.pipeline.prediction.dixon_coles import rho_bounds
from models.pipeline.prediction.score_matrix import full_score_matrix


_SAMPLE_SIZE = 20_000
_SAMPLE_SEED = 430
_TRUE_RHO = -0.12
_SCORE_LIMIT = 20


def test_dc_tau_matches_the_four_low_score_factors() -> None:
    assert dc_tau(0, 0, 2.0, 0.5, 0.1) == pytest.approx(0.9)
    assert dc_tau(0, 1, 2.0, 0.5, 0.1) == pytest.approx(1.2)
    assert dc_tau(1, 0, 2.0, 0.5, 0.1) == pytest.approx(1.05)
    assert dc_tau(1, 1, 2.0, 0.5, 0.1) == pytest.approx(0.9)
    assert dc_tau(2, 2, 2.0, 0.5, 0.1) == pytest.approx(1.0)


def test_rho_bounds_follow_non_negative_tau() -> None:
    assert rho_bounds(1.0, 1.0) == pytest.approx((-1.0, 1.0))
    assert rho_bounds(2.0, 2.0) == pytest.approx((-0.5, 0.25))
    with pytest.raises(ValueError, match="positive"):
        rho_bounds(0.0, 1.2)


def test_zero_rho_leaves_a_normalized_matrix_unchanged() -> None:
    matrix = full_score_matrix(1.4, 1.1)
    original = matrix.copy()

    adjusted = apply_dixon_coles(matrix, 1.4, 1.1, 0.0)

    assert np.allclose(adjusted, matrix)
    assert np.array_equal(matrix, original)


def test_negative_rho_boosts_draws_and_cuts_one_goal_wins() -> None:
    matrix = full_score_matrix(1.3, 1.1)
    original = matrix.copy()

    adjusted = apply_dixon_coles(matrix, 1.3, 1.1, -0.1)

    assert adjusted[0, 0] > matrix[0, 0]
    assert adjusted[1, 1] > matrix[1, 1]
    assert adjusted[1, 0] < matrix[1, 0]
    assert adjusted[0, 1] < matrix[0, 1]
    # Poza czterema niskimi wynikami tau = 1, a suma rozkładu zostaje.
    assert np.isclose(adjusted[2, 2], matrix[2, 2])
    assert np.isclose(adjusted.sum(), 1.0)
    assert np.all(adjusted >= 0.0)
    assert np.array_equal(matrix, original)


def test_rho_below_the_lower_bound_is_clipped() -> None:
    matrix = full_score_matrix(2.0, 2.0)
    lower, _upper = rho_bounds(2.0, 2.0)

    clipped = apply_dixon_coles(matrix, 2.0, 2.0, lower - 1.0)
    at_bound = apply_dixon_coles(matrix, 2.0, 2.0, lower)

    assert np.allclose(clipped, at_bound)
    assert np.isclose(clipped.sum(), 1.0)
    assert np.all(clipped >= 0.0)


def test_fit_rho_recovers_rho_from_dixon_coles_sample() -> None:
    # Krok siatki to 0.005, więc 20 tys. meczów ma zmieścić się w 0.02.
    rng = np.random.default_rng(_SAMPLE_SEED)
    lambda_home = rng.uniform(0.9, 1.8, size=_SAMPLE_SIZE)
    lambda_away = rng.uniform(0.8, 1.6, size=_SAMPLE_SIZE)
    home_goals, away_goals = _sample_dixon_coles(
        rng,
        lambda_home,
        lambda_away,
        _TRUE_RHO)

    fitted = fit_rho(lambda_home, lambda_away, home_goals, away_goals)

    assert fitted == pytest.approx(_TRUE_RHO, abs=0.02)


def test_flat_likelihood_keeps_the_first_grid_point() -> None:
    fitted = fit_rho(
        np.array([1.2, 1.4]),
        np.array([1.0, 0.8]),
        np.array([2, 3]),
        np.array([2, 4]),
        grid=np.array([0.05, -0.1, 0.0]))

    assert fitted == pytest.approx(0.05)


def test_apply_rejects_a_matrix_without_the_four_cells() -> None:
    with pytest.raises(ValueError, match="square"):
        apply_dixon_coles(np.ones((2, 3)), 1.0, 1.0, 0.0)
    with pytest.raises(ValueError, match="0-0"):
        apply_dixon_coles(np.ones((1, 1)), 1.0, 1.0, 0.0)
    matrix = full_score_matrix(1.2, 1.0)
    with pytest.raises(ValueError, match="finite"):
        apply_dixon_coles(matrix, 1.2, 1.0, math.nan)


def test_fit_rho_rejects_empty_uneven_and_empty_grid() -> None:
    empty = np.array([])
    with pytest.raises(ValueError, match="at least one match"):
        fit_rho(empty, empty, empty, empty)
    with pytest.raises(ValueError, match="same length"):
        fit_rho(
            np.array([1.0, 1.2]),
            np.array([1.0]),
            np.array([0.0]),
            np.array([0.0]))
    with pytest.raises(ValueError, match="non-empty"):
        fit_rho(
            np.array([1.0]),
            np.array([1.0]),
            np.array([0.0]),
            np.array([0.0]),
            grid=np.array([]))


def _sample_dixon_coles(
        rng: np.random.Generator,
        lambda_home: np.ndarray,
        lambda_away: np.ndarray,
        rho: float) -> tuple[np.ndarray, np.ndarray]:
    goals = np.arange(_SCORE_LIMIT + 1)
    home_pmf = _poisson_pmf(lambda_home, goals)
    away_pmf = _poisson_pmf(lambda_away, goals)
    joint = home_pmf[:, :, None] * away_pmf[:, None, :]
    _apply_tau(joint, lambda_home, lambda_away, rho)
    flat = joint.reshape(joint.shape[0], -1)
    flat /= flat.sum(axis=1, keepdims=True)
    cdf = np.cumsum(flat, axis=1)
    draws = rng.random(flat.shape[0])
    indexes = (cdf < draws[:, None]).sum(axis=1)
    indexes = np.minimum(indexes, flat.shape[1] - 1)
    width = _SCORE_LIMIT + 1
    return (indexes // width, indexes % width)


def _apply_tau(
        joint: np.ndarray,
        lambda_home: np.ndarray,
        lambda_away: np.ndarray,
        rho: float) -> None:
    for index, (home_rate, away_rate) in enumerate(
            zip(lambda_home, lambda_away)):
        joint[index, 0, 0] *= dc_tau(0, 0, home_rate, away_rate, rho)
        joint[index, 0, 1] *= dc_tau(0, 1, home_rate, away_rate, rho)
        joint[index, 1, 0] *= dc_tau(1, 0, home_rate, away_rate, rho)
        joint[index, 1, 1] *= dc_tau(1, 1, home_rate, away_rate, rho)


def _poisson_pmf(rates: np.ndarray, goals: np.ndarray) -> np.ndarray:
    log_factorial = np.array([math.lgamma(goal + 1.0) for goal in goals])
    log_pmf = (
        -rates[:, None]
        + goals[None, :] * np.log(rates[:, None])
        - log_factorial[None, :])
    return np.exp(log_pmf)
