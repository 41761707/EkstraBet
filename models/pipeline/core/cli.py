"""Shared CLI entrypoint for all batch ML models."""

from __future__ import annotations

import argparse
import json
import logging
import sys
import warnings
from dataclasses import asdict, is_dataclass
from datetime import date
from datetime import datetime
from pathlib import Path
from typing import Any
from typing import Callable
from typing import Iterable
from typing import NamedTuple
from typing import Sequence
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from pydantic import ValidationError

from backend.config import REPO_ROOT
from backend.database import get_db_connection
from backend.repositories.model_statistics_maintenance_repository import (
    BetGenerationScope)
from backend.services.coupon_agent_service import PublishBatchReport
from backend.services.coupon_agent_service import publish_daily
from backend.services.model_statistics_maintenance_service import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_PREVIEW_LIMIT,
    StatisticsRefreshReport,
    refresh_model_statistics,
    replace_changed_finals)
from backend.timezone import WARSAW_TIME_ZONE
from models.pipeline.betting.commands import run_backtest_betting_strategy
from models.pipeline.betting.commands import run_build_betting_dataset
from models.pipeline.betting.commands import run_evaluate_betting_meta
from models.pipeline.betting.commands import run_predict_betting_meta
from models.pipeline.betting.commands import run_train_betting_meta
from models.pipeline.betting.config import load_betting_strategy_config
from models.pipeline.core.artifacts import load_meta
from models.pipeline.core.artifacts import load_model_artifact
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import MatchupInput
from models.pipeline.core.config import ModelRunConfig
from models.pipeline.core.config import load_model_config
from models.pipeline.core.registry import RegistryError
from models.pipeline.core.registry import get_trainer
from models.pipeline.data.match_history_repository import (
    ensure_predictions_allowed)
from models.pipeline.data.match_history_repository import (
    fetch_match_league_ids)
from models.pipeline.core.model_lineup import LineupEntry
from models.pipeline.core.model_lineup import ModelLineup
from models.pipeline.core.model_lineup import resolve_lineup
from models.pipeline.evaluation.commands import run_compare_models
from models.pipeline.evaluation.commands import run_model_lineup
from models.pipeline.evaluation.commands import run_promote_model
from models.pipeline.evaluation.commands import run_shadow_report
from models.pipeline.evaluation.commands import run_tune_draw_rule
from models.pipeline.core.model_roles import ModelRoles
from models.pipeline.core.model_roles import fetch_model_roles
from models.pipeline.core.registry import resolve_event_map
from models.pipeline.core.registry import resolve_model_id
from models.pipeline.core.registry import validate_events
from models.pipeline.data.hockey_history_repository import (
    fetch_current_rosters)
from models.pipeline.data.hockey_history_repository import (
    fetch_hockey_match_rosters)
from models.pipeline.data.hockey_history_repository import (
    fetch_hockey_player_stats)
from models.pipeline.data.hockey_history_repository import (
    fetch_upcoming_hockey_matches)
from models.pipeline.data.hockey_history_repository import (
    select_predictable_matches)
from models.pipeline.data.shared_history_context import SharedHistoryContext
from models.pipeline.data.shared_history_context import (
    build_shared_history_context)
from models.pipeline.features.hockey.lineup_strength import ProbableLineup
from models.pipeline.features.hockey.lineup_strength import (
    prepare_lineup_memory)
from models.pipeline.features.hockey.lineup_strength import (
    ratios_for_lineups)
from models.pipeline.lineups.hockey_roster_lineup import (
    load_roster_lineup)
from models.pipeline.prediction.hockey_player_props import (
    predict_hockey_props)
from models.pipeline.persistence.match_assessment_writer import (
    write_match_assessment)
from models.pipeline.persistence.prediction_writer import (
    lookup_prediction_ids)
from models.pipeline.persistence.prediction_writer import (
    map_hockey_chart_to_rows)
from models.pipeline.persistence.prediction_writer import (
    map_hockey_markets_to_rows)
from models.pipeline.persistence.prediction_writer import (
    map_predictions_to_rows)
from models.pipeline.persistence.prediction_writer import write_predictions
from models.pipeline.persistence.season_projection_writer import (
    ProjectionRunStatus,
    SeasonProjectionRun,
    compute_artifact_hash,
    fail_projection_run,
    start_projection_run,
    write_projection)
from models.pipeline.prediction.decision_rules import DrawBandRule
from models.pipeline.prediction.future_events_predictor import (
    FeatureCache)
from models.pipeline.prediction.future_events_predictor import (
    FutureEventsPredictor)
from models.pipeline.prediction.lineup_runner import build_lineup_predictors
from models.pipeline.prediction.lineup_runner import lineup_event_families
from models.pipeline.prediction.lineup_runner import lineup_rating_params
from models.pipeline.prediction.lineup_runner import persist_lineup_prediction
from models.pipeline.prediction.lineup_runner import predict_lineup_pair
from models.pipeline.prediction.hockey_markets import EXACT_SCORE_BASE_ID
from models.pipeline.prediction.hockey_markets import EXACT_SCORE_LAST_ID
from models.pipeline.prediction.hockey_markets import HOCKEY_MARKET_KEYS
from models.pipeline.prediction.hockey_markets import HockeyScoreDistribution
from models.pipeline.prediction.hockey_markets import derive_hockey_markets
from models.pipeline.prediction.hockey_markets import derive_hockey_score_chart
from models.pipeline.prediction.predictor import (
    predict_batch,
    predict_match,
    predict_season_batch)
from models.pipeline.simulation.config import (
    DEFAULT_SEED,
    DEFAULT_TRIALS,
    SeasonSimulationConfig,
    SimulationMode)
from models.pipeline.simulation.perf_budget import WallClock
from models.pipeline.simulation.perf_budget import peak_rss_mb
from models.pipeline.simulation.season_simulator import (
    DynamicSeasonSimulator)
from models.pipeline.features.hockey.team_features import (
    committed_goalie_state)
from models.pipeline.features.hockey.team_features import (
    load_hockey_team_feature_frame)
from models.pipeline.features.hockey.team_features import (
    projected_starter_save)
from models.pipeline.training.hockey_gbm_trainer import HockeyGoalsGbmModel
from models.pipeline.training.hockey_gbm_trainer import (
    ratings_config_from_params)
from models.pipeline.training.hockey_ratings_trainer import HockeyRatingsModel
from models.pipeline.training.hockey_ratings_trainer import (
    hockey_params_from_config)
from models.pipeline.training.hockey_ratings_trainer import (
    latest_team_save_rates)
from models.pipeline.training.hockey_ratings_trainer import load_training_frame
from models.pipeline.training.sklearn_trainer import evaluate, train

logger = logging.getLogger(__name__)

_PANDAS_SQLALCHEMY_WARNING = "pandas only supports SQLAlchemy connectable"


def _configure_logging(verbose: bool) -> None:
    # mysql.connector nie jest SQLAlchemy — warning psuje pasek tqdm
    warnings.filterwarnings(
        "ignore",
        category=UserWarning,
        message=_PANDAS_SQLALCHEMY_WARNING)
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def _add_shared_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to model JSON config")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")


class _FutureEventsParser(argparse.ArgumentParser):
    """Reject explicit family configs when ``--auto-models`` is set."""

    def parse_known_args(
            self,
            args: Sequence[str] | None = None,
            namespace: argparse.Namespace | None = None
            ) -> tuple[argparse.Namespace, list[str]]:
        parsed, extras = super().parse_known_args(args, namespace)
        _reject_explicit_configs_with_auto_models(self, parsed)
        return parsed, extras


def _reject_explicit_configs_with_auto_models(
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace) -> None:
    """parser.error when --auto-models carries a family config."""
    if not getattr(namespace, "auto_models", False):
        return
    explicit = [
        flag for flag, value in (
            ("--result-config", getattr(namespace, "result_config", None)),
            ("--btts-config", getattr(namespace, "btts_config", None)),
            ("--goals-config", getattr(namespace, "goals_config", None)))
        if value is not None]
    if not explicit:
        return
    listed = ", ".join(explicit)
    parser.error(f"--auto-models cannot be combined with {listed}")


def _add_future_config_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--result-config",
        "--result_config",
        dest="result_config",
        type=Path,
        default=None,
        help="Optional result-family config path")
    parser.add_argument(
        "--btts-config",
        "--btts_config",
        dest="btts_config",
        type=Path,
        default=None,
        help="Optional BTTS-family config path")
    parser.add_argument(
        "--goals-config",
        "--goals_config",
        dest="goals_config",
        type=Path,
        default=None,
        help="Optional goals-family config path")
    parser.add_argument(
        "--auto-models",
        action="store_true",
        help=(
            "Use the champion and challenger lineup from the "
            "database instead of explicit family configs"))
    parser.add_argument(
        "--write-db",
        action="store_true",
        help="Persist predictions for inputs carrying match_id")
    parser.add_argument(
        "--select-finals",
        action="store_true",
        help="Persist each family's highest probability as final")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")


def build_parser() -> argparse.ArgumentParser:
    """Build the shared model runner argument parser."""
    parser = argparse.ArgumentParser(
        prog="model_runner",
        description="EkstraBet shared ML pipeline runner")
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        parser_class=_FutureEventsParser)

    train_parser = subparsers.add_parser("train", help="Train a model")
    _add_shared_args(train_parser)

    evaluate_parser = subparsers.add_parser(
        "evaluate", help="Evaluate a trained model")
    _add_shared_args(evaluate_parser)

    match_parser = subparsers.add_parser(
        "assess-match", help="Assess a single finished match")
    _add_shared_args(match_parser)
    match_parser.add_argument("--match-id", required=True, type=int)
    match_parser.add_argument(
        "--write-db",
        action="store_true",
        help="Persist assessment to match_model_assessments")

    batch_parser = subparsers.add_parser(
        "assess-batch", help="Assess matches in batch")
    _add_shared_args(batch_parser)
    batch_parser.add_argument("--season-id", type=int, default=None)
    batch_parser.add_argument(
        "--match-ids",
        type=str,
        default=None,
        help="Comma-separated match ids")
    batch_parser.add_argument(
        "--write-db",
        action="store_true",
        help="Persist assessments to match_model_assessments")

    pair_parser = subparsers.add_parser(
        "predict-pair",
        help=(
            "Predict future-event families for one pair "
            "(family configs, or --auto-models)"))
    _add_future_config_args(pair_parser)
    pair_parser.add_argument("--home", required=True, type=int)
    pair_parser.add_argument("--away", required=True, type=int)
    pair_parser.add_argument(
        "--as-of", required=True, type=date.fromisoformat)
    pair_parser.add_argument("--league-id", type=int, default=None)
    pair_parser.add_argument("--season-id", type=int, default=None)
    pair_parser.add_argument("--match-id", type=int, default=None)

    future_batch_parser = subparsers.add_parser(
        "predict-batch",
        help=(
            "Predict future-event families from a JSON pair list "
            "or upcoming DB matches with result='0' "
            "(family configs, or --auto-models)"))
    _add_future_config_args(future_batch_parser)
    future_batch_parser.add_argument(
        "--pairs-file",
        type=Path,
        help="JSON list containing MatchupInput-compatible objects")
    future_batch_parser.add_argument(
        "--league-id",
        type=int,
        default=None,
        help=(
            "Limit auto-loaded upcoming matches to one league "
            "(ignored when --pairs-file is set)"))
    future_batch_parser.add_argument(
        "--date-from",
        type=date.fromisoformat,
        default=date.today(),
        help="Upcoming batch start date when --pairs-file is omitted")
    future_batch_parser.add_argument(
        "--date-to",
        type=date.fromisoformat,
        default=None,
        help="Exclusive upcoming batch end date")

    refresh_parser = subparsers.add_parser(
        "refresh-statistics",
        help=(
            "Generate model bets (optional scope filters) then settle "
            "all pending final_predictions / priced-market bets"),
        description=(
            "Two-phase maintenance cycle. Scope flags "
            "(--league-id, --season-id, --match-id, --date-from, "
            "--date-to) filter bet generation only. Settlement always "
            "drains every pending final_prediction and priced-market "
            "bet, regardless of those filters."))
    # Wspólny tekst: filtry nie ograniczają settlementu
    bet_gen_scope_help = (
        "Bet-generation filter only; settlement ignores this and "
        "drains all pending rows")
    refresh_parser.add_argument(
        "--league-id",
        type=int,
        default=None,
        help=bet_gen_scope_help)
    refresh_parser.add_argument(
        "--season-id",
        type=int,
        default=None,
        help=bet_gen_scope_help)
    refresh_parser.add_argument(
        "--match-id",
        type=int,
        default=None,
        help=bet_gen_scope_help)
    refresh_parser.add_argument(
        "--date-from",
        type=date.fromisoformat,
        default=None,
        help=(
            "Inclusive match date lower bound for bet generation "
            "(YYYY-MM-DD); settlement ignores date filters"))
    refresh_parser.add_argument(
        "--date-to",
        type=date.fromisoformat,
        default=None,
        help=(
            "Inclusive match date upper bound for bet generation "
            "(YYYY-MM-DD); settlement ignores date filters"))
    refresh_parser.add_argument(
        "--backfill",
        action="store_true",
        help=(
            "Include finished matches in bet generation; requires a scope "
            "filter (--league-id, --season-id, --match-id, or date range)"))
    refresh_parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help="Settlement keyset page size (default: 500)")
    refresh_parser.add_argument(
        "--write-db",
        action="store_true",
        help="Persist changes; omit for dry-run")
    refresh_parser.add_argument(
        "--preview",
        action="store_true",
        help=(
            "Dry-run with sample planned writes in the JSON report; "
            "scope filters also apply to settlement"))
    refresh_parser.add_argument(
        "--preview-limit",
        type=int,
        default=DEFAULT_PREVIEW_LIMIT,
        help=(
            "Max planned-write samples when --preview is set "
            f"(default: {DEFAULT_PREVIEW_LIMIT})"))
    refresh_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")

    simulate_parser = subparsers.add_parser(
        "simulate-season",
        help=(
            "Run Monte Carlo season-end projection and cache the result "
            "(requires --goals-config)"))
    simulate_parser.add_argument(
        "--goals-config",
        "--goals_config",
        dest="goals_config",
        type=Path,
        required=True,
        help="Goals Poisson config used for lambda inference")
    simulate_parser.add_argument(
        "--league-id",
        required=True,
        type=int,
        help="Football league id")
    simulate_parser.add_argument(
        "--season-id",
        required=True,
        type=int,
        help="Season id")
    simulate_parser.add_argument(
        "--mode",
        required=True,
        choices=[mode.value for mode in SimulationMode],
        help="from_now (fixed played matches) or from_season_start")
    simulate_parser.add_argument(
        "--trials",
        type=int,
        default=DEFAULT_TRIALS,
        help=f"Number of Monte Carlo trials (default: {DEFAULT_TRIALS})")
    simulate_parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help=f"RNG seed (default: {DEFAULT_SEED})")
    simulate_parser.add_argument(
        "--no-progress",
        action="store_true",
        help="Disable tqdm progress bar on stderr")
    simulate_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")

    hockey_parser = subparsers.add_parser(
        "predict-hockey",
        help="Predict NHL team markets for the next predictable matches")
    hockey_parser.add_argument(
        "--league-id",
        required=True,
        type=int,
        help="Hockey league id (NHL is 45)")
    hockey_parser.add_argument(
        "--match-ids",
        type=str,
        default=None,
        help=(
            "Comma-separated match ids; each id must also be the next "
            "predictable game for both clubs"))
    hockey_parser.add_argument(
        "--write-db",
        action="store_true",
        help="Persist predictions; omit for a dry-run")
    hockey_parser.add_argument(
        "--select-finals",
        action="store_true",
        help="Persist each family's highest probability as final")
    hockey_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")

    props_parser = subparsers.add_parser(
        "predict-hockey-props",
        help="Predict beta NHL skater props for the next matches")
    props_parser.add_argument(
        "--league-id",
        required=True,
        type=int,
        help="Hockey league id (NHL is 45)")
    props_parser.add_argument(
        "--match-ids",
        type=str,
        default=None,
        help=(
            "Comma-separated match ids; each id must also be the next "
            "predictable game for both clubs"))
    props_parser.add_argument(
        "--write-db",
        action="store_true",
        help="Persist player_predictions; omit for a dry-run")
    props_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")
    _add_betting_parsers(subparsers)
    _add_coupon_agent_parser(subparsers)
    _add_compare_models_parser(subparsers)
    _add_tune_draw_rule_parser(subparsers)
    _add_shadow_report_parser(subparsers)
    _add_model_lineup_parser(subparsers)
    _add_promote_model_parser(subparsers)
    return parser


def _add_betting_parsers(
        subparsers: argparse._SubParsersAction) -> None:
    """Register EB-18 commands. Settlement is not one of them."""
    dataset_parser = subparsers.add_parser(
        "build-betting-dataset",
        help="Build a betting dataset from predictions and odds")
    _add_betting_dataset_args(dataset_parser)
    train_parser = subparsers.add_parser(
        "train-betting-meta",
        help="Train the betting meta-model and save its artifact")
    _add_betting_dataset_args(train_parser)
    _add_artifact_arg(train_parser)
    evaluate_parser = subparsers.add_parser(
        "evaluate-betting-meta",
        help="Score the saved meta-model on the out-of-sample window")
    _add_betting_dataset_args(evaluate_parser)
    _add_artifact_arg(evaluate_parser)
    backtest_parser = subparsers.add_parser(
        "backtest-betting-strategy",
        help="Compare baselines and the meta-model on the same pairs")
    _add_betting_dataset_args(backtest_parser)
    _add_artifact_arg(backtest_parser)
    predict_parser = subparsers.add_parser(
        "predict-betting-meta",
        help="Insert verdicts for future pairs without training")
    _add_strategy_arg(predict_parser)
    _add_artifact_arg(predict_parser)
    predict_parser.add_argument(
        "--as-of",
        required=True,
        type=_parse_betting_as_of,
        help="Naive ISO datetime; only a later kickoff is scored")
    predict_parser.add_argument(
        "--allow-unready",
        action="store_true",
        help=(
            "Write verdicts even when metrics.json fails the "
            "strategy gate. The coupon agent still ignores them"))
    predict_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")


def _add_betting_dataset_args(parser: argparse.ArgumentParser) -> None:
    """Require both betting configs. The artifact is a separate flag."""
    _add_training_arg(parser)
    _add_strategy_arg(parser)
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging")


def _add_training_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--training-config",
        required=True,
        type=Path,
        help="Path to the betting training JSON config")


def _add_strategy_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--strategy-config",
        required=True,
        type=Path,
        help="Path to the betting strategy JSON config")


def _add_artifact_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--artifact-dir",
        required=True,
        type=Path,
        help="Directory of model.joblib, metrics.json and meta.json")


def _parse_betting_as_of(value: str) -> datetime:
    """Parse a naive ISO datetime. A bare date is midnight."""
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "as-of must be an ISO datetime") from exc
    if parsed.tzinfo is not None:
        raise argparse.ArgumentTypeError("as-of must be a naive datetime")
    return parsed


def _parse_coupon_as_of(value: str) -> datetime:
    """Parse an ISO date or datetime. An offset is kept."""
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "as-of must be an ISO date or datetime") from exc
    return parsed


def _add_compare_models_parser(
        subparsers: argparse._SubParsersAction) -> None:
    """Register the offline champion and challenger report."""
    parser = subparsers.add_parser(
        "compare-models",
        help="Write an offline comparison report for a frozen test")
    parser.add_argument(
        "--spec",
        required=True,
        type=Path,
        help="Path to the offline gate JSON spec")


def _add_tune_draw_rule_parser(
        subparsers: argparse._SubParsersAction) -> None:
    """Register the calibration-window search for a draw-band rule."""
    parser = subparsers.add_parser(
        "tune-draw-rule",
        help="Fit a draw-band rule on the calibration window")
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Training config whose result family is tuned")
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="JSON path for the chosen rule")
    parser.add_argument(
        "--tuning-config",
        type=Path,
        default=None,
        help="Optional DrawRuleTuningConfig JSON")


def _add_shadow_report_parser(
        subparsers: argparse._SubParsersAction) -> None:
    """Register the live challenger check against the champion."""
    parser = subparsers.add_parser(
        "shadow-report",
        help="Score a challenger on finished matches in a date window")
    parser.add_argument(
        "--family",
        required=True,
        choices=("result", "btts", "over_25"),
        help="Market family: result, btts or over_25")
    parser.add_argument(
        "--champion-model",
        required=True,
        help="Champion model name in the football registry")
    parser.add_argument(
        "--challenger-model",
        required=True,
        help="Challenger model name in the football registry")
    parser.add_argument(
        "--date-from",
        required=True,
        type=date.fromisoformat,
        help="First kickoff date, inclusive")
    parser.add_argument(
        "--date-to",
        required=True,
        type=date.fromisoformat,
        help="Kickoff date exclusive upper bound")
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Path of the JSON report to write")


def _add_model_lineup_parser(
        subparsers: argparse._SubParsersAction) -> None:
    """Register the champion and challenger lineup printout."""
    subparsers.add_parser(
        "model-lineup",
        help="Print champion and challenger models by event family")


def _add_promote_model_parser(
        subparsers: argparse._SubParsersAction) -> None:
    """Register promotion and rollback of one football model."""
    parser = subparsers.add_parser(
        "promote-model",
        help="Promote a challenger or restore a retired model")
    parser.add_argument(
        "--model-name",
        required=True,
        help="Model name in the football registry and models table")
    parser.add_argument(
        "--event-family",
        action="append",
        required=True,
        help=(
            "Event family name for sport 1. "
            "Repeat for goal buckets and exact scores"))
    parser.add_argument(
        "--offline-report",
        type=Path,
        help="compare-models JSON. Required without --force")
    parser.add_argument(
        "--shadow-report",
        type=Path,
        help="shadow-report JSON. Required without --force")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Skip offline and shadow evidence. Used for rollback")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the SQL plan and do not write")


def _add_coupon_agent_parser(
        subparsers: argparse._SubParsersAction) -> None:
    """Register publish-coupon-agent. The database is process DB_*."""
    parser = subparsers.add_parser(
        "publish-coupon-agent",
        help="Publish today's coupons up to each agent's day limit",
        description=(
            "Reads the candidate pool and writes tipster coupons "
            "through get_db_connection() using DB_* of this process. "
            "There is no database-path argument and no file to import "
            "later. The command does not call HTTP and does not read "
            "a JWT. Each configured agent may publish several coupons "
            "for the current Warsaw day, up to that agent's limit."))
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--username",
        default=None,
        help=(
            "Publish this AGENTS username only. "
            "Omit to publish every agent"))
    group.add_argument(
        "--all",
        dest="publish_all",
        action="store_true",
        help=(
            "Publish every agent in AGENTS "
            "(same as omitting --username)"))
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Log legs and score per agent; do not insert coupons")
    parser.add_argument(
        "--as-of",
        type=_parse_coupon_as_of,
        default=None,
        help=(
            "ISO date or datetime for the Warsaw clock. "
            "Must be the current Warsaw day. Default: now"))
    parser.add_argument(
        "--allow-unready",
        action="store_true",
        help=(
            "Build the coupon from stored bet rows even when "
            "metrics.json fails the strategy gate"))


def _parse_match_ids(raw: str | None) -> list[int]:
    if not raw:
        return []
    return [int(part.strip()) for part in raw.split(",") if part.strip()]


def _result_to_dict(result: Any) -> dict[str, Any]:
    if hasattr(result, "model_dump"):
        payload = result.model_dump()
        return payload
    return dict(result)


def _json_value(value: Any) -> Any:
    if is_dataclass(value):
        return _json_value(asdict(value))
    if hasattr(value, "model_dump"):
        return _json_value(value.model_dump())
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    return value


def _uses_registered_trainer(config: ModelRunConfig) -> bool:
    """True when train/evaluate must call the registry, not sklearn."""
    if isinstance(config, FutureEventsRunConfig):
        return True
    return config.trainer in _REGISTERED_TRAINERS


def run_train(config_path: Path) -> dict[str, Any]:
    config = load_model_config(config_path)
    validate_events(config)
    if _uses_registered_trainer(config):
        report = get_trainer(config.trainer).train(config)
    else:
        report = train(config)
    return _result_to_dict(report)


def run_evaluate(config_path: Path) -> dict[str, Any]:
    config = load_model_config(config_path)
    validate_events(config)
    if _uses_registered_trainer(config):
        report = get_trainer(config.trainer).evaluate(config)
    else:
        report = evaluate(config)
    return _result_to_dict(report)


def run_assess_match(
        config_path: Path,
        match_id: int,
        write_db: bool) -> dict[str, Any]:
    config = load_model_config(config_path)
    validate_events(config)
    result = predict_match(match_id, config)
    if write_db:
        write_match_assessment(result)
    return _result_to_dict(result)


def run_assess_batch(
        config_path: Path,
        season_id: int | None,
        match_ids: list[int],
        write_db: bool) -> list[dict[str, Any]]:
    config = load_model_config(config_path)
    validate_events(config)
    if season_id is not None:
        results = predict_season_batch(season_id, config, write=write_db)
    elif match_ids:
        results = predict_batch(match_ids, config, write=write_db)
    else:
        raise ValueError("assess-batch requires --season-id or --match-ids")
    return [_result_to_dict(item) for item in results]


def _future_predictor(args: argparse.Namespace) -> FutureEventsPredictor:
    if (
            args.result_config is None
            and args.btts_config is None
            and args.goals_config is None):
        raise ValueError(
            "At least one of --result-config, --btts-config, "
            "or --goals-config is required")
    return FutureEventsPredictor.from_config_paths(
        args.result_config,
        args.btts_config,
        args.goals_config)


def _active_future_configs(
        predictor: FutureEventsPredictor) -> list[FutureEventsRunConfig]:
    configs: list[FutureEventsRunConfig] = []
    for config in (
            predictor.result_config,
            predictor.btts_config,
            predictor.goals_config):
        if config is not None:
            configs.append(config)
    return configs


def _build_predict_history_context(
        predictor: FutureEventsPredictor,
        matchups: Sequence[MatchupInput]
        ) -> SharedHistoryContext | None:
    """Fetch finished matches once for the given predict run."""
    if not matchups:
        return None
    configs = _active_future_configs(predictor)
    max_as_of = max(item.as_of_date for item in matchups)
    logger.info("Building shared history...")
    context = build_shared_history_context(
        configs[0].sport_id,
        max_as_of,
        [config.ratings for config in configs])
    logger.info(
        "History ready (%s finished, %s rating timelines)",
        len(context.finished_matches),
        len(context.ratings_by_key or {}))
    return context


def _predict_batch_progress(
        matchups: Sequence[MatchupInput]
        ) -> Iterable[MatchupInput]:
    """Wrap matchups in tqdm on stderr; disable when not a TTY."""
    from tqdm import tqdm

    # JSON wyniku idzie na stdout — pasek nie może mieszać się z kontraktem
    return tqdm(
        matchups,
        desc="predict-batch",
        unit="match",
        file=sys.stderr,
        disable=not sys.stderr.isatty(),
        dynamic_ncols=True,
        bar_format=(
            "{l_bar}{bar}| {n_fmt}/{total_fmt} matches "
            "[{elapsed}<{remaining}, {rate_fmt}]"))


def _result_decision_rule(
        predictor: FutureEventsPredictor) -> DrawBandRule | None:
    """Return the draw rule of the config that owns 1X2."""
    # Dedykowany model result i rodzina pochodna nie występują razem.
    result_config = predictor.result_config
    if result_config is not None:
        return result_config.decision_rule
    goals_config = predictor.goals_config
    if goals_config is None or "result" not in goals_config.derived_families:
        return None
    return goals_config.decision_rule


def _persist_future_prediction(
        predictor: FutureEventsPredictor,
        matchup: MatchupInput,
        prediction: dict[str, object],
        select_finals: bool) -> int:
    if matchup.match_id is None:
        raise ValueError("--write-db requires match_id for every pair")
    model_ids: dict[str, int] = {}
    event_ids: dict[str, int] = {}
    if predictor.result_config is not None:
        model_ids["result"] = resolve_model_id(
            predictor.result_config.model_name)
        event_ids.update(resolve_event_map(predictor.result_config.events))
    if predictor.btts_config is not None:
        model_ids["btts"] = resolve_model_id(
            predictor.btts_config.model_name)
        event_ids.update(resolve_event_map(predictor.btts_config.events))
    if predictor.goals_config is not None:
        goals_model_id = resolve_model_id(
            predictor.goals_config.model_name)
        model_ids["goals_poisson"] = goals_model_id
        event_ids.update(resolve_event_map(predictor.goals_config.events))
        for family in predictor.goals_config.derived_families:
            model_ids[family] = goals_model_id
    rows = map_predictions_to_rows(
        matchup.match_id,
        prediction,
        model_ids,
        event_ids,
        select_finals,
        _result_decision_rule(predictor))
    return write_predictions(rows)


class _AutoModelRun(NamedTuple):
    """Lineup, roles and history loaded before the first match."""

    lineup: ModelLineup
    predictors: list[tuple[LineupEntry, FutureEventsPredictor]]
    roles: ModelRoles
    event_families: dict[int, int]
    context: SharedHistoryContext | None


def _empty_lineup_written() -> dict[str, int]:
    return {"published": 0, "shadow": 0}


def _lineup_sport_id(lineup: ModelLineup) -> int:
    if not lineup.entries:
        return 1
    return lineup.entries[0].config.sport_id


def _prepare_lineup_prediction(
        matchups: Sequence[MatchupInput]) -> _AutoModelRun:
    """Load the lineup and event families once for the whole run."""
    lineup = resolve_lineup()
    predictors = build_lineup_predictors(lineup)
    sport_id = _lineup_sport_id(lineup)
    roles = fetch_model_roles(sport_id)
    # Rodziny zdarzeń są wspólne dla wszystkich meczów batcha.
    event_families = lineup_event_families(predictors)
    context = _build_lineup_history_context(lineup, matchups, sport_id)
    return _AutoModelRun(
        lineup,
        predictors,
        roles,
        event_families,
        context)


def _build_lineup_history_context(
        lineup: ModelLineup,
        matchups: Sequence[MatchupInput],
        sport_id: int) -> SharedHistoryContext | None:
    """Fetch finished matches once for every lineup rating set."""
    if not matchups:
        return None
    max_as_of = max(item.as_of_date for item in matchups)
    logger.info("Building shared history...")
    context = build_shared_history_context(
        sport_id,
        max_as_of,
        lineup_rating_params(lineup))
    logger.info(
        "History ready (%s finished, %s rating timelines)",
        len(context.finished_matches),
        len(context.ratings_by_key or {}))
    return context


def _matchup_from_pair_args(args: argparse.Namespace) -> MatchupInput:
    return MatchupInput(
        home_team_id=args.home,
        away_team_id=args.away,
        league_id=args.league_id,
        season_id=args.season_id,
        as_of_date=args.as_of,
        match_id=args.match_id)


def _run_auto_predict_pair(args: argparse.Namespace) -> dict[str, Any]:
    """Predict one matchup with the champion and challenger lineup."""
    matchup = _matchup_from_pair_args(args)
    _guard_prediction_leagues([matchup])
    prepared = _prepare_lineup_prediction([matchup])
    prediction = predict_lineup_pair(
        matchup,
        prepared.predictors,
        context=prepared.context,
        feature_cache={})
    written = _empty_lineup_written()
    if args.write_db:
        written = persist_lineup_prediction(
            matchup,
            prepared.predictors,
            prediction,
            prepared.roles,
            args.select_finals,
            event_families=prepared.event_families)
    return {
        "matchup": matchup.model_dump(),
        "predictions": _json_value(prediction),
        "written": written}


def _append_skipped_lineup_result(
        results: list[dict[str, Any]],
        matchup: MatchupInput,
        exc: Exception) -> None:
    logger.error(
        "Skipping match_id=%s home=%s away=%s: %s",
        matchup.match_id,
        matchup.home_team_id,
        matchup.away_team_id,
        exc)
    results.append({
        "matchup": matchup.model_dump(),
        "predictions": None,
        "written": _empty_lineup_written(),
        "skipped": True,
        "error": str(exc)})


def _run_auto_predict_batch(args: argparse.Namespace) -> dict[str, Any]:
    """Predict upcoming matches with the lineup; skip a failed match."""
    from tqdm.contrib.logging import logging_redirect_tqdm

    raw_matchups = _load_batch_matchups(args)
    matchups = [MatchupInput.model_validate(item) for item in raw_matchups]
    _guard_prediction_leagues(matchups)
    prepared = _prepare_lineup_prediction(matchups)
    feature_cache: FeatureCache = {}
    results: list[dict[str, Any]] = []
    skipped = 0
    progress = _predict_batch_progress(matchups)
    # skipi na stderr nie mogą nadpisać paska — tqdm.write czyści i odrysowuje
    with logging_redirect_tqdm():
        for matchup in progress:
            try:
                prediction = predict_lineup_pair(
                    matchup,
                    prepared.predictors,
                    context=prepared.context,
                    feature_cache=feature_cache)
            except Exception as exc:
                skipped += 1
                _append_skipped_lineup_result(results, matchup, exc)
                continue
            written = _empty_lineup_written()
            if args.write_db:
                written = persist_lineup_prediction(
                    matchup,
                    prepared.predictors,
                    prediction,
                    prepared.roles,
                    args.select_finals,
                    event_families=prepared.event_families)
            results.append({
                "matchup": matchup.model_dump(),
                "predictions": _json_value(prediction),
                "written": written,
                "skipped": False})
    return {
        "processed": len(matchups),
        "predicted": len(matchups) - skipped,
        "skipped": skipped,
        "results": results}


def run_predict_pair(args: argparse.Namespace) -> dict[str, Any]:
    """Run configured future-event artifacts for one matchup."""
    if getattr(args, "auto_models", False):
        return _run_auto_predict_pair(args)
    matchup = _matchup_from_pair_args(args)
    _guard_prediction_leagues([matchup])
    predictor = _future_predictor(args)
    context = _build_predict_history_context(predictor, [matchup])
    prediction = predictor.predict_pair(matchup, context=context)
    written = 0
    if args.write_db:
        written = _persist_future_prediction(
            predictor, matchup, prediction, args.select_finals)
    return {
        "matchup": matchup.model_dump(),
        "predictions": _json_value(prediction),
        "written": written
    }


def run_predict_batch(args: argparse.Namespace) -> dict[str, Any]:
    """Run future-event artifacts; skip matchups that cannot be predicted."""
    if getattr(args, "auto_models", False):
        return _run_auto_predict_batch(args)
    from tqdm.contrib.logging import logging_redirect_tqdm

    raw_matchups = _load_batch_matchups(args)
    matchups = [MatchupInput.model_validate(item) for item in raw_matchups]
    _guard_prediction_leagues(matchups)
    predictor = _future_predictor(args)
    context = _build_predict_history_context(predictor, matchups)
    feature_cache: FeatureCache = {}
    results: list[dict[str, Any]] = []
    skipped = 0
    progress = _predict_batch_progress(matchups)
    # skipi na stderr nie mogą nadpisać paska — tqdm.write czyści i odrysowuje
    with logging_redirect_tqdm():
        for matchup in progress:
            try:
                prediction = predictor.predict_pair(
                    matchup, context=context, feature_cache=feature_cache)
            except Exception as exc:
                skipped += 1
                logger.error(
                    "Skipping match_id=%s home=%s away=%s: %s",
                    matchup.match_id,
                    matchup.home_team_id,
                    matchup.away_team_id,
                    exc)
                results.append({
                    "matchup": matchup.model_dump(),
                    "predictions": None,
                    "written": 0,
                    "skipped": True,
                    "error": str(exc)
                })
                continue
            written = 0
            if args.write_db:
                written = _persist_future_prediction(
                    predictor, matchup, prediction, args.select_finals)
            results.append({
                "matchup": matchup.model_dump(),
                "predictions": _json_value(prediction),
                "written": written,
                "skipped": False
            })
    return {
        "processed": len(matchups),
        "predicted": len(matchups) - skipped,
        "skipped": skipped,
        "results": results
    }


def _guard_prediction_leagues(
        matchups: Sequence[MatchupInput]) -> None:
    """Block model predictions when a matchup belongs to league 42."""
    unresolved = [
        matchup.match_id
        for matchup in matchups
        if matchup.league_id is None and matchup.match_id is not None]
    known = fetch_match_league_ids(unresolved)
    for matchup in matchups:
        league_id = matchup.league_id
        if league_id is None and matchup.match_id is not None:
            league_id = known.get(matchup.match_id)
        ensure_predictions_allowed(league_id)


def _load_batch_matchups(args: argparse.Namespace) -> list[dict[str, Any]]:
    ensure_predictions_allowed(getattr(args, "league_id", None))
    if args.pairs_file is not None:
        with args.pairs_file.open(encoding="utf-8") as handle:
            payload = json.load(handle)
        if not isinstance(payload, list):
            raise ValueError("--pairs-file must contain a JSON list")
        return payload
    from models.pipeline.data.match_history_repository import (
        fetch_upcoming_matches)

    frame = fetch_upcoming_matches(
        1,
        args.date_from,
        args.date_to,
        league_id=args.league_id)
    return [{
        "home_team_id": int(row["home_team"]),
        "away_team_id": int(row["away_team"]),
        "league_id": _optional_int(row.get("league")),
        "season_id": _optional_int(row.get("season")),
        "as_of_date": _as_of_date(row["game_date"]),
        "match_id": int(row["id"])
    } for _, row in frame.iterrows()]


def _as_of_date(value: Any) -> date:
    """Normalize DB kickoff timestamps to calendar dates."""
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    stamp = pd.Timestamp(value)
    return stamp.date()


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        if bool(np.isnan(value)):
            return None
    except TypeError:
        pass
    return int(value)


def run_refresh_statistics(
        args: argparse.Namespace
) -> StatisticsRefreshReport:
    """Generate scoped bets, then settle all pending outcomes."""
    if args.preview and args.write_db:
        raise ValueError("--preview cannot be combined with --write-db")
    if args.preview_limit <= 0:
        raise ValueError("preview_limit must be a positive integer")
    scope = BetGenerationScope(
        league_id=args.league_id,
        season_id=args.season_id,
        match_id=args.match_id,
        date_from=args.date_from,
        date_to=args.date_to,
        backfill=bool(args.backfill))
    dry_run = not bool(args.write_db)
    preview = bool(args.preview)
    # Bez --preview scope dotyczy tylko generate_bets; z --preview
    # settlement też respektuje filtry zakresu
    if preview:
        settlement_note = (
            "settlement uses the same scope filters as bet generation")
    else:
        settlement_note = (
            "settlement drains all pending final_predictions and "
            "priced-market bets (scope filters do not apply)")
    logger.info(
        "refresh-statistics dry_run=%s preview=%s preview_limit=%s "
        "backfill=%s batch_size=%s; bet-generation scope league_id=%s "
        "season_id=%s match_id=%s date_from=%s date_to=%s; %s",
        dry_run,
        preview,
        args.preview_limit,
        scope.backfill,
        args.batch_size,
        scope.league_id,
        scope.season_id,
        scope.match_id,
        scope.date_from,
        scope.date_to,
        settlement_note)
    return refresh_model_statistics(
        scope,
        batch_size=args.batch_size,
        dry_run=dry_run,
        preview=preview,
        preview_limit=args.preview_limit)


def _season_round_progress(
        config: SeasonSimulationConfig,
        *,
        enabled: bool
) -> Callable[[Sequence[int]], Iterable[int]] | None:
    """Return a tqdm wrapper over round numbers, or None when disabled."""
    if not enabled:
        return None

    def _wrap(round_numbers: Sequence[int]) -> Iterable[int]:
        from tqdm import tqdm

        return tqdm(
            round_numbers,
            desc=(
                f"simulate-season L{config.league_id} "
                f"S{config.season_id}"),
            unit="round",
            dynamic_ncols=True,
            file=sys.stderr,
            bar_format=(
                "{l_bar}{bar}| {n_fmt}/{total_fmt} rounds "
                "[{elapsed}<{remaining}, {rate_fmt}]"),
            postfix={
                "mode": config.mode.value,
                "trials": config.n_trials
            })

    return _wrap


def run_simulate_season(args: argparse.Namespace) -> dict[str, Any]:
    """Run season Monte Carlo offline and atomically cache the projection."""
    goals_config = load_model_config(args.goals_config)
    if not isinstance(goals_config, FutureEventsRunConfig):
        raise TypeError("--goals-config must be a future-events config")
    if goals_config.task_type != "goals_poisson":
        raise ValueError("--goals-config must use task_type=goals_poisson")
    mode = SimulationMode(args.mode)
    config = SeasonSimulationConfig(
        league_id=args.league_id,
        season_id=args.season_id,
        mode=mode,
        n_trials=args.trials,
        seed=args.seed)
    artifact_hash = compute_artifact_hash(goals_config.artifact_dir)
    started_at = datetime.utcnow()
    run_id = start_projection_run(SeasonProjectionRun(
        league_id=config.league_id,
        season_id=config.season_id,
        mode=config.mode,
        status=ProjectionRunStatus.RUNNING,
        model_name=goals_config.model_name,
        model_version=goals_config.model_version,
        artifact_hash=artifact_hash,
        n_trials=config.n_trials,
        seed=config.seed,
        fixed_matches=0,
        simulated_matches=0,
        input_fingerprint="",
        started_at=started_at))
    round_progress = _season_round_progress(
        config, enabled=not bool(getattr(args, "no_progress", False)))
    wall_seconds = 0.0
    try:
        predictor = FutureEventsPredictor(goals_config=goals_config)
        with WallClock() as clock:
            result = DynamicSeasonSimulator(predictor).run(
                config, round_progress=round_progress)
        wall_seconds = clock.elapsed
        write_projection(
            result,
            result.input_fingerprint,
            model_name=goals_config.model_name,
            model_version=goals_config.model_version,
            artifact_hash=artifact_hash,
            run_id=run_id,
            started_at=started_at)
    except Exception as exc:
        # fail statusu nie może maskować pierwotnego błędu symulacji
        try:
            fail_projection_run(run_id, str(exc))
        except Exception as fail_exc:
            logger.error(
                "Failed to mark projection run_id=%s as FAILED "
                "after simulation error: %s",
                run_id,
                fail_exc,
                exc_info=True)
        raise
    rss = peak_rss_mb()
    return {
        "run_id": run_id,
        "league_id": config.league_id,
        "season_id": config.season_id,
        "mode": config.mode.value,
        "n_trials": config.n_trials,
        "seed": config.seed,
        "model_name": goals_config.model_name,
        "model_version": goals_config.model_version,
        "artifact_hash": artifact_hash,
        "input_fingerprint": result.input_fingerprint,
        "fixed_matches": result.fixed_matches,
        "simulated_matches": result.simulated_matches,
        "teams": len(result.projections),
        "wall_seconds": round(wall_seconds, 2),
        "peak_rss_mb": (
            None if rss is None else round(rss, 1))
    }


_HOCKEY_RATINGS_TRAINER = "HockeyRatingsTrainer"
_HOCKEY_GBM_TRAINER = "HockeyGbmTrainer"
_HOCKEY_PREDICTION_CONFIGS = REPO_ROOT / "models" / "configs" / "prediction"
# load_model_config wymaga output_columns. Te taski ich nie mają.
_HOCKEY_TASKS_WITHOUT_TEAM_MARKETS = frozenset({
    "player_props"})
_REGISTERED_TRAINERS = frozenset({
    "HockeyPlayerPropsTrainer"})
_NEUTRAL_LINEUP_RATIOS = {
    "home_off_ratio": 1.0,
    "away_off_ratio": 1.0,
    "home_def_ratio": 1.0,
    "away_def_ratio": 1.0}


class _HockeyFixture(NamedTuple):
    home_team: int
    away_team: int
    game_date: datetime | None
    season: int | None


_ClubLineup = ProbableLineup | None
_PreparedLineup = tuple[int, _HockeyFixture, _ClubLineup, _ClubLineup]


def run_predict_hockey_props(args: argparse.Namespace) -> dict[str, Any]:
    """Predict beta skater props from the current roster.

    Omitting ``--write-db`` is a dry-run.
    """
    requested = _unique_match_ids(_parse_match_ids(args.match_ids))
    match_ids = _hockey_match_ids(int(args.league_id), requested)
    report = predict_hockey_props(
        int(args.league_id),
        match_ids,
        write_db=bool(args.write_db))
    report["ignored_match_ids"] = _ignored_match_ids(requested, match_ids)
    return report


def run_predict_hockey(args: argparse.Namespace) -> dict[str, Any]:
    """Predict NHL team markets from the current ``hockey_rosters`` sheet.

    Without ``--match-ids`` the command scores the next predictable
    game of each club. Omitting ``--write-db`` is a dry-run. A club
    missing from the roster stays at ratio 1.
    """
    configs = _active_hockey_configs()
    if not configs:
        raise ValueError("No active hockey team-model configs were found")
    requested = _unique_match_ids(_parse_match_ids(args.match_ids))
    match_ids = _hockey_match_ids(args.league_id, requested)
    report = {
        "league_id": args.league_id,
        "match_ids": match_ids,
        "ignored_match_ids": _ignored_match_ids(requested, match_ids),
        "dry_run": not bool(args.write_db),
        "models": []}
    if not match_ids:
        logger.warning(
            "No predictable hockey matches for league %s", args.league_id)
        return report
    upcoming = _upcoming_hockey_index(args.league_id)
    report["models"] = _score_hockey_configs(
        configs,
        match_ids,
        upcoming,
        args.league_id,
        write_db=bool(args.write_db),
        select_finals=bool(args.select_finals))
    return report


def _score_hockey_configs(
        configs: list[tuple[ModelRunConfig, int]],
        match_ids: list[int],
        upcoming: dict[int, _HockeyFixture],
        league_id: int,
        write_db: bool,
        select_finals: bool) -> list[dict[str, Any]]:
    """Score each artifact. One failure does not stop the others."""
    scored: list[dict[str, Any]] = []
    for config, model_id in configs:
        try:
            scored.append(_predict_hockey_config(
                config,
                model_id,
                match_ids,
                upcoming,
                league_id,
                write_db=write_db,
                select_finals=select_finals))
        except Exception as exc:
            logger.error(
                "Skipping hockey config %s: %s",
                config.model_name,
                exc)
    if not scored:
        raise ValueError("No hockey team model produced predictions")
    return scored


def _active_hockey_configs() -> list[tuple[ModelRunConfig, int]]:
    """Load prediction configs whose NHL team model is active."""
    if not _HOCKEY_PREDICTION_CONFIGS.is_dir():
        raise FileNotFoundError(
            "Hockey prediction configs not found: "
            f"{_HOCKEY_PREDICTION_CONFIGS}")
    loaded: list[tuple[ModelRunConfig, int]] = []
    for path in sorted(_HOCKEY_PREDICTION_CONFIGS.glob("*.json")):
        task_type = _prediction_task_type(path)
        if task_type is None and _is_betting_strategy_config(path):
            # Poprawna strategia piłkarska nie jest modelem hokeja.
            logger.info(
                "Skipping prediction config %s "
                "because it is a betting strategy",
                path.name)
            continue
        if task_type is None and _json_without_task_type(path):
            # Rejestr składu nie jest configiem modelu drużyny.
            continue
        if task_type in _HOCKEY_TASKS_WITHOUT_TEAM_MARKETS:
            continue
        config = load_model_config(path)
        if not _is_hockey_team_config(config):
            continue
        try:
            model_id = resolve_model_id(config.model_name)
        except RegistryError:
            logger.info(
                "Skipping hockey config %s because the model is inactive",
                config.model_name)
            continue
        if _artifact_recommends_inactive(config):
            logger.warning(
                "Skipping hockey config %s because recommended_active is 0",
                config.model_name)
            continue
        loaded.append((config, model_id))
    return loaded


def _is_betting_strategy_config(path: Path) -> bool:
    """Return whether the file is a valid betting strategy config."""
    try:
        load_betting_strategy_config(path)
    except (OSError, UnicodeError, json.JSONDecodeError, ValidationError):
        return False
    return True


def _json_without_task_type(path: Path) -> bool:
    """True when the file is JSON and does not declare task_type.

    Invalid JSON returns False so the caller still aborts on it.
    """
    try:
        with path.open(encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return False
    if not isinstance(raw, dict):
        return False
    return not isinstance(raw.get("task_type"), str)


def _prediction_task_type(path: Path) -> str | None:
    """Read task_type without validating a team-model config."""
    try:
        with path.open(encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    if not isinstance(raw, dict):
        return None
    task_type = raw.get("task_type")
    if not isinstance(task_type, str):
        return None
    return task_type


def _is_hockey_team_config(config: ModelRunConfig) -> bool:
    """True for sport 2 configs that emit the 18 team markets."""
    if config.sport_id != 2:
        return False
    return all(key in config.events for key in HOCKEY_MARKET_KEYS)


def _hockey_match_ids(league_id: int, requested: list[int]) -> list[int]:
    """Keep requested ids that are the next game for both clubs."""
    predictable = select_predictable_matches(league_id, datetime.now())
    if not requested:
        return predictable
    allowed = set(predictable)
    kept = [match_id for match_id in requested if match_id in allowed]
    ignored = _ignored_match_ids(requested, kept)
    if ignored:
        logger.warning(
            "Ignoring hockey match ids that are not the next "
            "predictable game for both clubs: %s",
            ignored)
    return kept


def _ignored_match_ids(
        requested: list[int],
        selected: list[int]) -> list[int]:
    chosen = set(selected)
    return [match_id for match_id in requested if match_id not in chosen]


def _unique_match_ids(match_ids: list[int]) -> list[int]:
    seen: set[int] = set()
    unique: list[int] = []
    for match_id in match_ids:
        if match_id in seen:
            continue
        seen.add(match_id)
        unique.append(match_id)
    return unique


def _upcoming_hockey_index(league_id: int) -> dict[int, _HockeyFixture]:
    """Map an unplayed match id to clubs, date and season."""
    frame = fetch_upcoming_hockey_matches(league_id)
    return _fixtures_from_frame(frame)


def _fixtures_from_frame(frame: pd.DataFrame) -> dict[int, _HockeyFixture]:
    index: dict[int, _HockeyFixture] = {}
    if frame.empty:
        return index
    dates = (
        frame["game_date"].tolist()
        if "game_date" in frame.columns
        else [None] * len(frame))
    seasons = (
        frame["season"].tolist()
        if "season" in frame.columns
        else [None] * len(frame))
    for match_id, home_team, away_team, game_date, season in zip(
            frame["match_id"].tolist(),
            frame["home_team"].tolist(),
            frame["away_team"].tolist(),
            dates,
            seasons):
        index[int(match_id)] = _HockeyFixture(
            int(home_team),
            int(away_team),
            _optional_datetime(game_date),
            _optional_season(season))
    return index


def _optional_datetime(value: object) -> datetime | None:
    if value is None or pd.isna(value):
        return None
    parsed = pd.Timestamp(value).to_pydatetime()
    if parsed.tzinfo is not None:
        return parsed.replace(tzinfo=None)
    return parsed


def _optional_season(value: object) -> int | None:
    if value is None or pd.isna(value):
        return None
    return int(value)


def _predict_hockey_config(
        config: ModelRunConfig,
        model_id: int,
        match_ids: list[int],
        upcoming: dict[int, _HockeyFixture],
        league_id: int,
        write_db: bool,
        select_finals: bool) -> dict[str, Any]:
    """Score one active artifact and optionally persist its rows."""
    if config.trainer == _HOCKEY_GBM_TRAINER:
        return _predict_hockey_gbm(
            config,
            model_id,
            match_ids,
            upcoming,
            league_id,
            write_db,
            select_finals)
    if config.trainer != _HOCKEY_RATINGS_TRAINER:
        raise ValueError(
            f"Hockey prediction does not support trainer {config.trainer}")
    model = _load_hockey_ratings_model(config)
    saves = _hockey_team_save_rates(config, league_id)
    event_ids = resolve_event_map(config.events)
    params = hockey_params_from_config(config)
    prepared = _in_game_date_order(
        _prepared_lineups(match_ids, upcoming))
    history, goalies = _lineup_history_if_needed(
        prepared, league_id, params.lineup_baseline_games)
    matches: list[dict[str, Any]] = []
    written = 0
    for match_id, fixture, home_lineup, away_lineup in prepared:
        ratios = _ratios_or_none(
            match_id, home_lineup, away_lineup, history, fixture)
        starter_saves = _lineup_starter_saves(
            match_id, fixture, home_lineup, away_lineup, saves, goalies)
        match_report, rows = _predict_one_hockey_match(
            model,
            match_id,
            fixture.home_team,
            fixture.away_team,
            saves,
            starter_saves,
            model_id,
            event_ids,
            select_finals,
            ratios)
        match_report["written"] = 0
        if write_db:
            match_report["written"] = _store_hockey_team_prediction(
                match_id,
                model_id,
                rows,
                select_finals)
            written += int(match_report["written"])
        matches.append(match_report)
    return {
        "model_name": config.model_name,
        "model_id": model_id,
        "predictions": sum(item["predictions"] for item in matches),
        "finals": sum(item["finals"] for item in matches),
        "written": written,
        "matches": matches}


def _artifact_recommends_inactive(config: ModelRunConfig) -> bool:
    """True when the saved run says this artifact must stay off."""
    meta = load_meta(config.artifact_dir)
    if "recommended_active" not in meta:
        return False
    return meta.get("recommended_active") in (0, 0.0, False)


def _predict_hockey_gbm(
        config: ModelRunConfig,
        model_id: int,
        match_ids: list[int],
        upcoming: dict[int, _HockeyFixture],
        league_id: int,
        write_db: bool,
        select_finals: bool) -> dict[str, Any]:
    """Score the GBM artifact from pre-match team features."""
    model = _load_hockey_gbm_model(config)
    params = hockey_params_from_config(config)
    prepared = _in_game_date_order(
        _prepared_lineups(match_ids, upcoming))
    projected = {
        match_id: (home, away)
        for match_id, _fixture, home, away in prepared}
    features = load_hockey_team_feature_frame(
        league_id,
        baseline_games=params.lineup_baseline_games,
        projected=projected,
        ratings_config=ratings_config_from_params(params),
        goalie_half_life_days=params.goalie_half_life_days)
    indexed = features.drop_duplicates("match_id").set_index("match_id")
    event_ids = resolve_event_map(config.events)
    matches: list[dict[str, Any]] = []
    written = 0
    for match_id, fixture, home_lineup, away_lineup in prepared:
        if match_id not in indexed.index:
            logger.warning(
                "Hockey GBM features are missing for match %s", match_id)
            continue
        _warn_missing_gbm_lineup(
            match_id, fixture, home_lineup, away_lineup)
        row = indexed.loc[match_id]
        if isinstance(row, pd.DataFrame):
            row = row.iloc[0]
        rows, markets, final_keys = _hockey_prediction_rows(
            match_id,
            model_id,
            model.score_distribution(row),
            event_ids,
            select_finals)
        match_report = {
            "match_id": match_id,
            "home_team": fixture.home_team,
            "away_team": fixture.away_team,
            "predictions": len(rows),
            "finals": len(final_keys),
            "final_keys": final_keys,
            "markets": markets,
            "lineup_fallback": home_lineup is None and away_lineup is None,
            "written": 0}
        if write_db:
            match_report["written"] = _store_hockey_team_prediction(
                match_id,
                model_id,
                rows,
                select_finals)
            written += int(match_report["written"])
        matches.append(match_report)
    return {
        "model_name": config.model_name,
        "model_id": model_id,
        "predictions": sum(item["predictions"] for item in matches),
        "finals": sum(item["finals"] for item in matches),
        "written": written,
        "matches": matches}


def _store_hockey_team_prediction(
        match_id: int,
        model_id: int,
        rows: list[Any],
        select_finals: bool) -> int:
    """Persist markets and replace a changed final in one transaction.

    The previous pick is read first. Its final and the unsettled bet
    are removed before the new final is inserted. The commit runs
    only after that insert succeeds.
    """
    with get_db_connection() as connection:
        try:
            # Stara piątka znika przed upsertem, w tej samej transakcji.
            _delete_replaced_exact_scores(
                connection, match_id, model_id, rows)
            if select_finals:
                # Stare identyfikatory odczytujemy przed zapisem.
                _replace_existing_finals(
                    match_id, model_id, rows, connection)
            written = write_predictions(
                rows, connection, values_are_percent=True)
            connection.commit()
        except Exception:
            connection.rollback()
            raise
    return written


def _delete_replaced_exact_scores(
        connection: Any,
        match_id: int,
        model_id: int,
        rows: list[Any]) -> None:
    """Drop exact scores that fell out of this model's new five.

    Buckets and team markets stay. An empty five clears every
    catalog score for the match and model.
    """
    kept = [
        int(row.event_id)
        for row in rows
        if _is_exact_score_event(int(row.event_id))]
    cursor = connection.cursor()
    try:
        if kept:
            placeholders = ", ".join(["%s"] * len(kept))
            sql = (
                "DELETE FROM predictions "
                "WHERE match_id = %s AND model_id = %s "
                "AND event_id BETWEEN %s AND %s "
                f"AND event_id NOT IN ({placeholders})")
            params: tuple[Any, ...] = (
                match_id,
                model_id,
                EXACT_SCORE_BASE_ID,
                EXACT_SCORE_LAST_ID,
                *kept)
        else:
            sql = (
                "DELETE FROM predictions "
                "WHERE match_id = %s AND model_id = %s "
                "AND event_id BETWEEN %s AND %s")
            params = (
                match_id,
                model_id,
                EXACT_SCORE_BASE_ID,
                EXACT_SCORE_LAST_ID)
        cursor.execute(sql, params)
    finally:
        cursor.close()


def _is_exact_score_event(event_id: int) -> bool:
    return EXACT_SCORE_BASE_ID <= event_id <= EXACT_SCORE_LAST_ID


def _hockey_prediction_rows(
        match_id: int,
        model_id: int,
        distribution: HockeyScoreDistribution,
        event_ids: dict[str, int],
        select_finals: bool):
    """Build market rows and chart rows from one final-score grid."""
    markets = derive_hockey_markets(distribution)
    rows = map_hockey_markets_to_rows(
        match_id, model_id, markets, event_ids, select_finals)
    final_keys = [
        key
        for key, row in zip(HOCKEY_MARKET_KEYS, rows)
        if row.is_final]
    chart = derive_hockey_score_chart(distribution)
    rows.extend(map_hockey_chart_to_rows(
        match_id, model_id, chart, event_ids))
    return rows, markets, final_keys


def _replace_existing_finals(
        match_id: int,
        model_id: int,
        rows: list[Any],
        conn: Any) -> None:
    """Drop a changed pick when its prediction row already exists.

    The caller owns ``conn`` and commits after the new final is
    written. This read happens before that write so the old event
    can still be found.
    """
    event_ids = [int(row.event_id) for row in rows if row.is_final]
    found = lookup_prediction_ids(match_id, model_id, event_ids, conn)
    new_ids = [
        found[event_id]
        for event_id in event_ids
        if event_id in found]
    if not new_ids:
        logger.warning(
            "Skipping changed-final replacement for match %s model %s: "
            "selected prediction rows do not exist yet",
            match_id,
            model_id)
        return
    replace_changed_finals(match_id, model_id, new_ids, conn)


def _load_hockey_gbm_model(config: ModelRunConfig) -> HockeyGoalsGbmModel:
    """Load the fitted Poisson GBM artifact for one config."""
    model = load_model_artifact(config.artifact_dir)
    if not isinstance(model, HockeyGoalsGbmModel):
        raise TypeError(
            f"Artifact for {config.model_name} is not a HockeyGoalsGbmModel")
    return model


def _warn_missing_gbm_lineup(
        match_id: int,
        fixture: _HockeyFixture,
        home: _ClubLineup,
        away: _ClubLineup) -> None:
    if home is None and away is None:
        logger.warning(
            "No hockey roster for match %s teams %s and %s; "
            "using team-average strength and team-average goalie "
            "save percentage",
            match_id,
            fixture.home_team,
            fixture.away_team)
        return
    if home is None or away is None:
        missing = fixture.home_team if home is None else fixture.away_team
        logger.warning(
            "No hockey roster for match %s team %s; "
            "using team-average strength for that club",
            match_id,
            missing)


def _load_hockey_ratings_model(config: ModelRunConfig) -> HockeyRatingsModel:
    """Load the fitted attack-defense artifact for one config."""
    model = load_model_artifact(config.artifact_dir)
    if not isinstance(model, HockeyRatingsModel):
        raise TypeError(
            f"Artifact for {config.model_name} is not a HockeyRatingsModel")
    return model


def _hockey_team_save_rates(
        config: ModelRunConfig,
        league_id: int) -> dict[int, float]:
    """Decayed starter save rate each club carries into the next game."""
    params = hockey_params_from_config(config)
    if params.league_id != league_id:
        logger.warning(
            "Config %s league_id=%s differs from --league-id %s",
            config.model_name,
            params.league_id,
            league_id)
    logger.info("Loading hockey goalie save rates for league %s", league_id)
    frame = load_training_frame(league_id, params.goalie_half_life_days)
    return latest_team_save_rates(frame, params.goalie_half_life_days)


def _in_game_date_order(
        prepared: list[_PreparedLineup]) -> list[_PreparedLineup]:
    """Score earlier games first so one rating state stays forward."""
    return sorted(prepared, key=_prepared_date_key)


def _prepared_date_key(
        item: _PreparedLineup) -> tuple[int, datetime, int]:
    fixture = item[1]
    moment = fixture.game_date
    if moment is None:
        return (1, datetime.max, item[0])
    return (0, moment, item[0])


def _prepared_lineups(
        match_ids: list[int],
        upcoming: dict[int, _HockeyFixture]) -> list[_PreparedLineup]:
    roster = fetch_current_rosters()
    prepared = []
    for match_id in match_ids:
        fixture = upcoming.get(match_id)
        if fixture is None:
            logger.warning(
                "Predictable hockey match %s is missing from upcoming rows",
                match_id)
            continue
        home = _resolve_club_lineup(match_id, fixture.home_team, roster)
        away = _resolve_club_lineup(match_id, fixture.away_team, roster)
        prepared.append((match_id, fixture, home, away))
    return prepared


def _lineup_history_if_needed(
        prepared: list[_PreparedLineup],
        league_id: int,
        baseline_games: int) -> tuple[Any | None, Any | None]:
    """Load roster memory and goalie form once, when a lineup exists."""
    # Jedna strona wystarczy, żeby odtworzyć historię raz na zapytanie.
    needed = any(
        home is not None or away is not None
        for _match_id, _fixture, home, away in prepared)
    if not needed:
        return None, None
    logger.info("Loading hockey roster history for lineup strength")
    rosters = fetch_hockey_match_rosters(league_id)
    stats = fetch_hockey_player_stats(league_id)
    return (
        prepare_lineup_memory(rosters, stats, baseline_games),
        committed_goalie_state(stats))


def _lineup_starter_saves(
        match_id: int,
        fixture: _HockeyFixture,
        home: _ClubLineup,
        away: _ClubLineup,
        team_saves: dict[int, float],
        goalies: Any | None) -> tuple[float | None, float | None]:
    """Starter save from the roster. Team average stays separate."""
    return (
        _club_starter_save(
            match_id, fixture.home_team, home, fixture.game_date,
            team_saves, goalies),
        _club_starter_save(
            match_id, fixture.away_team, away, fixture.game_date,
            team_saves, goalies))


def _club_starter_save(
        match_id: int,
        team_id: int,
        lineup: _ClubLineup,
        moment: datetime | None,
        team_saves: dict[int, float],
        goalies: Any | None) -> float | None:
    """Use the dressed net, or the club average when it cannot be scored."""
    team_save = team_saves.get(team_id)
    if lineup is None or goalies is None or moment is None:
        return team_save
    dressed = projected_starter_save(lineup, goalies, moment, match_id)
    if dressed is None:
        if _lineup_has_goalie(lineup):
            logger.warning(
                "No starter save for match %s team %s; "
                "using the team-average save percentage",
                match_id,
                team_id)
        return team_save
    return dressed


def _lineup_has_goalie(lineup: ProbableLineup) -> bool:
    return any(
        player.position is not None
        and str(player.position).strip().upper() == "G"
        for player in lineup.players)


def _ratios_or_none(
        match_id: int,
        home: _ClubLineup,
        away: _ClubLineup,
        history: Any | None,
        fixture: _HockeyFixture) -> dict[str, float] | None:
    if home is None and away is None:
        return None
    if history is None:
        return None
    if home is None or away is None:
        missing = fixture.home_team if home is None else fixture.away_team
        logger.warning(
            "No hockey roster for match %s team %s; "
            "using team-average strength for that club",
            match_id,
            missing)
    moment = fixture.game_date or datetime.now().replace(tzinfo=None)
    season = 0 if fixture.season is None else fixture.season
    try:
        return ratios_for_lineups(
            home,
            away,
            None,
            None,
            moment,
            season,
            memory=history)
    except ValueError as exc:
        logger.warning(
            "Could not score lineup for match %s: %s", match_id, exc)
        return None


def _resolve_club_lineup(
        match_id: int,
        team_id: int,
        roster: pd.DataFrame) -> _ClubLineup:
    """Read one club from ``hockey_rosters``. Empty sheet stays typical."""
    return load_roster_lineup(roster, int(team_id), int(match_id))


def _predict_one_hockey_match(
        model: HockeyRatingsModel,
        match_id: int,
        home_team: int,
        away_team: int,
        team_saves: dict[int, float],
        starter_saves: tuple[float | None, float | None],
        model_id: int,
        event_ids: dict[str, int],
        select_finals: bool,
        ratios: dict[str, float] | None) -> tuple[dict[str, Any], list[Any]]:
    """Score one match. Missing ratios keep average lineup strength."""
    fallback = ratios is None
    used = _NEUTRAL_LINEUP_RATIOS if fallback else ratios
    if fallback:
        # Brak składu obu drużyn: średnia siła i średni bramkarz.
        logger.warning(
            "No hockey roster for match %s teams %s and %s; "
            "using team-average strength and team-average goalie "
            "save percentage",
            match_id,
            home_team,
            away_team)
    home_starter, away_starter = starter_saves
    distribution = model.score_distribution(
        home_team,
        away_team,
        home_starter_save=home_starter,
        away_starter_save=away_starter,
        home_team_save=team_saves.get(home_team),
        away_team_save=team_saves.get(away_team),
        home_off_ratio=used["home_off_ratio"],
        away_off_ratio=used["away_off_ratio"],
        home_def_ratio=used["home_def_ratio"],
        away_def_ratio=used["away_def_ratio"])
    rows, markets, final_keys = _hockey_prediction_rows(
        match_id,
        model_id,
        distribution,
        event_ids,
        select_finals)
    report = {
        "match_id": match_id,
        "home_team": home_team,
        "away_team": away_team,
        "predictions": len(rows),
        "finals": len(final_keys),
        "final_keys": final_keys,
        "markets": markets,
        "lineup_fallback": fallback,
        "home_off_ratio": used["home_off_ratio"],
        "away_off_ratio": used["away_off_ratio"],
        "home_def_ratio": used["home_def_ratio"],
        "away_def_ratio": used["away_def_ratio"]}
    return report, rows


_COUPON_AGENT_OK = frozenset({
    "published",
    "already_published",
    "no_bet"})


def _coupon_agent_now() -> datetime:
    """Return the current Warsaw time for an omitted --as-of."""
    return datetime.now(ZoneInfo(WARSAW_TIME_ZONE))


def run_publish_coupon_agent(
        args: argparse.Namespace) -> PublishBatchReport:
    """Publish one calendar day. No HTTP, no JWT, no import file."""
    as_of = args.as_of
    if as_of is None:
        as_of = _coupon_agent_now()
    # Brak --username i --all to ta sama pętla. Ścieżka bazy zostaje
    # w repozytoriach (get_db_connection), nie w argumentach komendy.
    username = args.username
    allow_unready = bool(getattr(args, "allow_unready", False))
    logger.info(
        "publish-coupon-agent username=%s dry_run=%s as_of=%s "
        "allow_unready=%s",
        username if username is not None else "*",
        bool(args.dry_run),
        as_of.isoformat(),
        allow_unready)
    return publish_daily(
        as_of,
        username=username,
        dry_run=bool(args.dry_run),
        allow_unready=allow_unready)


def _coupon_agent_exit_code(report: PublishBatchReport) -> int:
    """Return 1 when any agent is missing or the status is unknown.

    I/O never reaches this helper: it propagates and ``main`` exits 1.
    A batch ``missing_user`` still lists every agent, then exits 1.
    """
    failed = [
        item.username
        for item in report.reports
        if item.status not in _COUPON_AGENT_OK]
    if not failed:
        return 0
    logger.error(
        "publish-coupon-agent failed username=%s",
        ",".join(failed))
    return 1


def main(argv: Sequence[str] | None = None) -> int:
    """CLI main used by models/scripts/model_runner.py."""
    parser = build_parser()
    args = parser.parse_args(argv)
    _configure_logging(bool(getattr(args, "verbose", False)))
    exit_code = 0

    try:
        if args.command == "train":
            payload = run_train(args.config)
        elif args.command == "evaluate":
            payload = run_evaluate(args.config)
        elif args.command == "assess-match":
            payload = run_assess_match(
                args.config, args.match_id, args.write_db)
        elif args.command == "assess-batch":
            payload = run_assess_batch(
                args.config,
                args.season_id,
                _parse_match_ids(args.match_ids),
                args.write_db)
        elif args.command == "predict-pair":
            payload = run_predict_pair(args)
        elif args.command == "predict-batch":
            payload = run_predict_batch(args)
        elif args.command == "refresh-statistics":
            payload = run_refresh_statistics(args)
        elif args.command == "simulate-season":
            payload = run_simulate_season(args)
        elif args.command == "predict-hockey":
            payload = run_predict_hockey(args)
        elif args.command == "predict-hockey-props":
            payload = run_predict_hockey_props(args)
        elif args.command == "build-betting-dataset":
            payload = run_build_betting_dataset(args)
        elif args.command == "train-betting-meta":
            payload = run_train_betting_meta(args)
        elif args.command == "evaluate-betting-meta":
            payload = run_evaluate_betting_meta(args)
        elif args.command == "backtest-betting-strategy":
            payload = run_backtest_betting_strategy(args)
        elif args.command == "predict-betting-meta":
            payload = run_predict_betting_meta(args)
        elif args.command == "publish-coupon-agent":
            payload = run_publish_coupon_agent(args)
            exit_code = _coupon_agent_exit_code(payload)
        elif args.command == "compare-models":
            payload = run_compare_models(args)
        elif args.command == "tune-draw-rule":
            payload = run_tune_draw_rule(args)
        elif args.command == "shadow-report":
            payload = run_shadow_report(args)
        elif args.command == "model-lineup":
            payload = run_model_lineup(args)
        elif args.command == "promote-model":
            payload = run_promote_model(args)
        else:
            parser.error(f"Unknown command: {args.command}")
    except Exception as exc:
        logger.error("Command failed: %s", exc)
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 1

    print(json.dumps(
        {"ok": exit_code == 0, "result": _json_value(payload)},
        default=str,
        indent=2))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
