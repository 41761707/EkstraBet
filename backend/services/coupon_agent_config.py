"""Weights and hard limits for the coupon-agent selector."""

from __future__ import annotations

from dataclasses import dataclass

from backend.config import REPO_ROOT


# Sufit fazy testowej: najwyżej 4 zdarzenia i iloczyn kursów 6.
# Pojedyncze zdarzenie poniżej 1.5 nie wchodzi do puli. Kara 0.10
# odcina słabe zdarzenie, które mieści się w suficie, ale prawie nic
# nie wnosi. Dwa kursy 2.4 (iloczyn 5.76) mogą wejść razem.
# Dwa kursy 3.0 (iloczyn 9) nie wejdą.

SINGLE_MIN_ODDS = 2.30
MAX_COMBINED_ODDS = 6.00
SHORT_MIN_MATCHES = 4
AKO_MIN_MATCHES = 8
MAX_COUPONS_HARD_CAP = 5

_LIMIT_KIND_AKO = "ako"
_LIMIT_KIND_SHORT = "short"
_SHORT_COUPON_STEPS = (
    (4, 1),
    (20, 2),
    (30, 3),
    (40, 4),
    (50, 5))
_AKO_COUPON_STEPS = (
    (8, 1),
    (40, 2),
    (60, 3),
    (90, 4),
    (120, 5))


@dataclass(frozen=True)
class SelectorConfig:
    """Limits and weights for one pass of the coupon selector.

    ``max_legs`` is the hard cap on legs. ``min_leg_odds`` is the
    lowest price one event may have. ``min_combined_odds`` is the
    lowest legal product of leg prices. ``max_combined_odds`` is a
    hard ceiling on that product. ``leg_penalty`` is subtracted
    once per leg after the first from the sum of leg scores.
    """

    max_legs: int = 4
    min_legs: int = 1
    max_candidates: int = 200
    beam_width: int = 500
    w_confidence: float = 1.0
    w_disagreement: float = 1.5
    w_longshot: float = 0.75
    min_probability: float = 0.35
    max_abs_edge_pp: float = 15.0
    stake_units: float = 1.0
    min_leg_odds: float = 1.5
    max_combined_odds: float = 6.0
    min_combined_odds: float = 0.0
    leg_penalty: float = 0.10


@dataclass(frozen=True)
class AgentSpec:
    """One system username, selector override and daily play rules.

    ``selector`` replaces the default weights and stake. ``None`` keeps
    ``SelectorConfig`` defaults, including ``stake_units`` of 1.
    ``min_matches`` is the day-match floor below which the agent stays
    out. ``limit_kind`` selects the coupon-count table: ``ako`` or
    ``short``.
    """

    username: str
    selector: SelectorConfig | None = None
    # Domyślne wartości trzymają stare konstrukcje AgentSpec w testach.
    min_matches: int = AKO_MIN_MATCHES
    limit_kind: str = _LIMIT_KIND_AKO


# Seed EB-11 i EB-52. Kolejny agent to nowy users + bankroll + wpis tutaj.
AGENTS: list[AgentSpec] = [
    AgentSpec(
        "agent-kuponowy",
        SelectorConfig(),
        min_matches=AKO_MIN_MATCHES,
        limit_kind=_LIMIT_KIND_AKO),
    AgentSpec(
        "agent-single",
        SelectorConfig(
            min_legs=1,
            max_legs=1,
            min_leg_odds=SINGLE_MIN_ODDS,
            min_combined_odds=SINGLE_MIN_ODDS,
            max_combined_odds=MAX_COMBINED_ODDS),
        min_matches=SHORT_MIN_MATCHES,
        limit_kind=_LIMIT_KIND_SHORT),
    AgentSpec(
        "agent-double",
        SelectorConfig(
            min_legs=2,
            max_legs=2,
            min_leg_odds=1.50,
            min_combined_odds=SINGLE_MIN_ODDS,
            max_combined_odds=MAX_COMBINED_ODDS),
        min_matches=SHORT_MIN_MATCHES,
        limit_kind=_LIMIT_KIND_SHORT)]


def daily_coupon_limit(match_count: int, limit_kind: str) -> int:
    """Return how many coupons one agent may publish for the day.

    ``short`` is Single and Double. ``ako`` is the combined-slip agent.
    The result never exceeds ``MAX_COUPONS_HARD_CAP``.
    """
    if match_count < 0:
        raise ValueError("match_count must be >= 0")
    if limit_kind == _LIMIT_KIND_SHORT:
        steps = _SHORT_COUPON_STEPS
        floor = SHORT_MIN_MATCHES
    elif limit_kind == _LIMIT_KIND_AKO:
        steps = _AKO_COUPON_STEPS
        floor = AKO_MIN_MATCHES
    else:
        raise ValueError(f"Unknown limit_kind {limit_kind}")
    if match_count < floor:
        return 0
    limit = 0
    for threshold, value in steps:
        if match_count >= threshold:
            limit = value
    return min(limit, MAX_COUPONS_HARD_CAP)


# Katalog EB-18. Bramka jest w strategy JSON (Brier, reliability, ROI).
# Brak katalogu albo raport poza bramką zostawia pulę predykcja–kurs.
BETTING_ARTIFACT_DIR = (
    REPO_ROOT / "models" / "artifacts" / "dev"
    / "football_betting_meta_v1")
BETTING_STRATEGY_PATH = (
    REPO_ROOT / "models" / "configs" / "prediction"
    / "football_betting_strategy_v1.json")
