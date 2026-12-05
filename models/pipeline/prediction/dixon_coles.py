"""Dixon-Coles low-score adjustment on a Poisson score matrix."""

from __future__ import annotations

import numpy as np


_TAU_FLOOR = 1e-10
_DEFAULT_RHO_START = -0.25
_DEFAULT_RHO_STOP = 0.1001
_DEFAULT_RHO_STEP = 0.005
_LOW_SCORES = ((0, 0), (0, 1), (1, 0), (1, 1))


def dc_tau(
        home_goals: int,
        away_goals: int,
        lambda_home: float,
        lambda_away: float,
        rho: float) -> float:
    """Return the Dixon-Coles factor for one exact score."""
    home_rate = float(lambda_home)
    away_rate = float(lambda_away)
    dependence = float(rho)
    if home_goals == 0 and away_goals == 0:
        return 1.0 - home_rate * away_rate * dependence
    if home_goals == 0 and away_goals == 1:
        return 1.0 + home_rate * dependence
    if home_goals == 1 and away_goals == 0:
        return 1.0 + away_rate * dependence
    if home_goals == 1 and away_goals == 1:
        return 1.0 - dependence
    return 1.0


def rho_bounds(
        lambda_home: float,
        lambda_away: float) -> tuple[float, float]:
    """Return rho limits that keep every low-score factor non-negative."""
    home_rate = float(lambda_home)
    away_rate = float(lambda_away)
    if (
            home_rate <= 0.0
            or away_rate <= 0.0
            or not np.isfinite(home_rate)
            or not np.isfinite(away_rate)):
        raise ValueError(
            "Dixon-Coles lambdas must be positive and finite")
    lower = max(-1.0 / home_rate, -1.0 / away_rate)
    upper = min(1.0 / (home_rate * away_rate), 1.0)
    return (lower, upper)


def apply_dixon_coles(
        matrix: np.ndarray,
        lambda_home: float,
        lambda_away: float,
        rho: float) -> np.ndarray:
    """Multiply the four low-score cells by tau and renormalize."""
    adjusted = _copy_low_score_matrix(matrix)
    if not np.isfinite(rho):
        raise ValueError("Dixon-Coles rho must be finite")
    # Rho poza przedziałem dałoby ujemne tau na niskim wyniku.
    clipped = _clip_rho(float(lambda_home), float(lambda_away), float(rho))
    for home_goals, away_goals in _LOW_SCORES:
        adjusted[home_goals, away_goals] *= dc_tau(
            home_goals,
            away_goals,
            lambda_home,
            lambda_away,
            clipped)
    np.maximum(adjusted, 0.0, out=adjusted)
    total = float(adjusted.sum())
    if total <= 0.0 or not np.isfinite(total):
        raise ValueError("Score matrix could not be normalized")
    return adjusted / total


def fit_rho(
        lambda_home: np.ndarray,
        lambda_away: np.ndarray,
        home_goals: np.ndarray,
        away_goals: np.ndarray,
        grid: np.ndarray | None = None) -> float:
    """Return the grid rho that maximizes the tau log-likelihood."""
    home_rates, away_rates, home_scores, away_scores = _match_columns(
        lambda_home,
        lambda_away,
        home_goals,
        away_goals)
    rho_grid = _resolve_rho_grid(grid)
    # Człon Poissona nie zależy od rho: poprawka zachowuje sumę rozkładu.
    tau = _tau_for_grid(
        home_rates,
        away_rates,
        home_scores,
        away_scores,
        rho_grid)
    log_likelihood = np.log(np.maximum(tau, _TAU_FLOOR)).sum(axis=1)
    # Remis na siatce rozstrzyga wcześniejszy punkt, bez interpolacji.
    return float(rho_grid[int(np.argmax(log_likelihood))])


def _copy_low_score_matrix(matrix: np.ndarray) -> np.ndarray:
    score_matrix = np.asarray(matrix, dtype=float).copy()
    if (
            score_matrix.ndim != 2
            or score_matrix.shape[0] != score_matrix.shape[1]):
        raise ValueError("Score matrix must be square")
    if score_matrix.shape[0] < 2:
        raise ValueError(
            "Score matrix must include scores 0-0, 0-1, 1-0 and 1-1")
    return score_matrix


def _clip_rho(
        lambda_home: float,
        lambda_away: float,
        rho: float) -> float:
    lower, upper = rho_bounds(lambda_home, lambda_away)
    return float(min(max(rho, lower), upper))


def _match_columns(
        lambda_home: np.ndarray,
        lambda_away: np.ndarray,
        home_goals: np.ndarray,
        away_goals: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    home_rates = _match_vector(lambda_home)
    away_rates = _match_vector(lambda_away)
    home_scores = _match_vector(home_goals)
    away_scores = _match_vector(away_goals)
    length = home_rates.size
    if length == 0:
        raise ValueError("Dixon-Coles fit requires at least one match")
    widths = (away_rates.size, home_scores.size, away_scores.size)
    if any(width != length for width in widths):
        raise ValueError("Dixon-Coles inputs must have the same length")
    return (home_rates, away_rates, home_scores, away_scores)


def _match_vector(values: np.ndarray) -> np.ndarray:
    vector = np.asarray(values, dtype=float).reshape(-1)
    if not np.all(np.isfinite(vector)):
        raise ValueError("Dixon-Coles inputs must be finite")
    return vector


def _resolve_rho_grid(grid: np.ndarray | None) -> np.ndarray:
    if grid is None:
        return np.arange(
            _DEFAULT_RHO_START,
            _DEFAULT_RHO_STOP,
            _DEFAULT_RHO_STEP)
    resolved = np.asarray(grid, dtype=float).reshape(-1)
    if resolved.size == 0 or not np.all(np.isfinite(resolved)):
        raise ValueError(
            "Dixon-Coles rho grid must be non-empty and finite")
    return resolved


def _tau_for_grid(
        lambda_home: np.ndarray,
        lambda_away: np.ndarray,
        home_goals: np.ndarray,
        away_goals: np.ndarray,
        rho_grid: np.ndarray) -> np.ndarray:
    rho = rho_grid[:, None]
    home_rate = lambda_home[None, :]
    away_rate = lambda_away[None, :]
    home_score = home_goals[None, :]
    away_score = away_goals[None, :]
    tau = np.ones((rho_grid.size, lambda_home.size), dtype=float)
    both_zero = (home_score == 0.0) & (away_score == 0.0)
    away_only = (home_score == 0.0) & (away_score == 1.0)
    home_only = (home_score == 1.0) & (away_score == 0.0)
    both_one = (home_score == 1.0) & (away_score == 1.0)
    tau = np.where(both_zero, 1.0 - home_rate * away_rate * rho, tau)
    tau = np.where(away_only, 1.0 + home_rate * rho, tau)
    tau = np.where(home_only, 1.0 + away_rate * rho, tau)
    tau = np.where(both_one, 1.0 - rho, tau)
    return tau
