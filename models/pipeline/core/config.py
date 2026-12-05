"""Configuration models for the shared ML pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

import numpy as np
from pydantic import BaseModel, Field, field_validator, model_validator

from backend.config import REPO_ROOT
from models.pipeline.prediction.decision_rules import DrawBandRule


def _resolve_artifact_dir(value: Any) -> Path:
    """Resolve relative artifact paths against the repository root."""
    path = Path(value)
    if path.is_absolute():
        return path
    return (REPO_ROOT / path).resolve()


class FeatureConfig(BaseModel):
    """Feature extraction settings for a model run."""

    source_columns: list[str] = Field(default_factory=list)
    required_columns: list[str] = Field(default_factory=list)
    imputable_columns: list[str] = Field(default_factory=list)
    include_goals_as_features: bool = False
    missing_data_policy: str = "reject_required_impute_optional"
    sport_id: int | None = None
    # require/exclude_positive_xg: filtr zbioru treningowego, nie assess
    require_positive_xg: bool = False
    exclude_positive_xg: bool = False

    @model_validator(mode="after")
    def _validate_xg_flags(self) -> FeatureConfig:
        if self.require_positive_xg and self.exclude_positive_xg:
            raise ValueError(
                "require_positive_xg and exclude_positive_xg "
                "are mutually exclusive")
        return self


class TrainingConfig(BaseModel):
    """Training hyperparameters and split settings."""

    algorithm: str = "HistGradientBoostingClassifier"
    test_size: float = 0.2
    validation_size: float = 0.1
    random_state: int = 42
    calibration_method: str = "isotonic"
    class_thresholds: dict[str, float] = Field(
        default_factory=lambda: {"draw_abs_score": 0.15})


class LabelerConfig(BaseModel):
    """Weak-label formula parameters for played-better supervision."""

    temperature: float = 1.0
    draw_threshold: float = 0.15
    weights: dict[str, float] = Field(default_factory=dict)


class ModelRunConfig(BaseModel):
    """Validated runtime configuration for one model command."""

    model_name: str
    sport_id: int
    task_type: str
    artifact_dir: Path
    events: dict[str, int | str] = Field(default_factory=dict)
    feature_config: FeatureConfig
    training_config: TrainingConfig | None = None
    labeler_config: LabelerConfig = Field(default_factory=LabelerConfig)
    source_table: str = "matches"
    required_columns: list[str] = Field(default_factory=list)
    feature_builder: str
    labeler: str
    trainer: str = "SklearnTrainer"
    output_columns: list[str] = Field(default_factory=list)
    write_policy: str = "upsert"
    assessment_type: str = "PLAYED_BETTER"
    model_version: str = "1.0.0"
    config_path: Path | None = None

    @field_validator("artifact_dir", mode="before")
    @classmethod
    def _coerce_artifact_dir(cls, value: Any) -> Path:
        return _resolve_artifact_dir(value)

    @model_validator(mode="after")
    def _validate_required_fields(self) -> ModelRunConfig:
        if not self.output_columns:
            raise ValueError("output_columns must not be empty")
        if not str(self.artifact_dir):
            raise ValueError("artifact_path must not be empty")
        if not self.feature_builder:
            raise ValueError("feature_builder is required")
        if not self.labeler:
            raise ValueError("labeler is required")
        return self


class PredictionResult(BaseModel):
    """Assessment output for a single finished match."""

    match_id: int
    model_id: int
    probabilities: dict[str, float]
    final_event_key: str
    feature_snapshot: dict[str, Any] = Field(default_factory=dict)
    confidence: float | None = None
    dominance_score: float | None = None
    model_version: str = "1.0.0"
    assessment_type: str = "PLAYED_BETTER"
    sport_id: int = 1
    artifact_path: str | None = None


class TrainingReport(BaseModel):
    """Summary returned after a successful training run."""

    model_name: str
    model_version: str
    artifact_dir: str
    metrics: dict[str, Any] = Field(default_factory=dict)
    feature_columns: list[str] = Field(default_factory=list)
    n_train: int = 0
    n_test: int = 0
    skipped_matches: int = 0


class EvaluationReport(BaseModel):
    """Summary returned after model evaluation."""

    model_name: str
    model_version: str
    metrics: dict[str, Any] = Field(default_factory=dict)
    n_samples: int = 0
    skipped_matches: int = 0


class ChronoSplit(BaseModel):
    """Date boundaries for train, validation and calibration windows."""

    validation_from: date | None = None
    calibration_from: date | None = None


class FootballContextParams(BaseModel):
    """Shrinkage and window settings for football context features."""

    league_shrink_matches: float = Field(default=60.0, gt=0.0)
    team_shrink_matches: float = Field(default=6.0, gt=0.0)
    league_prior_days: int = Field(default=730, ge=30)
    fatigue_days: int = Field(default=14, ge=1)


def _static_column_needs_context(column: str) -> bool:
    """Return whether a static column is a context feature."""
    return "_ctx_" in column


_RESULT_EVENT_KEYS = ("result_home", "result_draw", "result_away")
_BTTS_EVENT_KEYS = ("btts_yes", "btts_no")


def _validate_derived_families(
        task_type: str,
        families: list[str],
        events: dict[str, int | str]) -> None:
    """Require a Poisson task and the event keys of each derived family."""
    if not families:
        return
    if task_type != "goals_poisson":
        raise ValueError(
            "derived_families requires task_type='goals_poisson'")
    if "result" in families:
        _require_event_keys(events, "result", _RESULT_EVENT_KEYS)
    if "btts" in families:
        _require_event_keys(events, "btts", _BTTS_EVENT_KEYS)


def _validate_decision_rule(
        task_type: str,
        families: list[str],
        rule: DrawBandRule | None) -> None:
    """Allow a draw rule only on the config that owns 1X2."""
    if rule is None:
        return
    if task_type == "result" or "result" in families:
        return
    raise ValueError(
        "decision_rule requires task_type='result' "
        "or derived family 'result'")


def _require_event_keys(
        events: dict[str, int | str],
        family: str,
        required: tuple[str, ...]) -> None:
    missing = [key for key in required if key not in events]
    if not missing:
        return
    joined = ", ".join(missing)
    raise ValueError(
        f"derived family '{family}' requires events {joined}")


class FutureEventsRunConfig(ModelRunConfig):
    """Configuration for result, BTTS, or Poisson future-event runs."""

    sport_id: int = 1
    task_type: Literal["result", "btts", "goals_poisson"]
    window_size: int = Field(default=8, ge=1)
    ratings: dict[str, Any] = Field(default_factory=dict)
    sequence_feature_columns: list[str] = Field(default_factory=list)
    static_feature_columns: list[str] = Field(default_factory=list)
    date_to: date | None = None
    split: ChronoSplit | None = None
    fixed_epochs: int | None = Field(default=None, ge=1)
    batch_size: int = Field(default=64, ge=1)
    epochs: int = Field(default=50, ge=1)
    patience: int = Field(default=7, ge=1)
    learning_rate: float = Field(default=0.001, gt=0.0)
    lstm_units: int = Field(default=32, ge=1)
    dense_units: int = Field(default=32, ge=1)
    top_exact_scores: int = Field(default=5, ge=1)
    max_goals: int = Field(default=5, ge=1)
    normalize_sequences: bool = False
    league_embedding_dim: int = Field(default=0, ge=0)
    recency_half_life_days: int | None = Field(default=None, ge=1)
    calibration: Literal[
        "none", "temperature", "temperature_isotonic"] = "none"
    context_params: FootballContextParams | None = None
    goal_anchor: bool = False
    max_log_deviation: float = Field(default=1.5, gt=0.0)
    # Niezależny Poisson zostaje domyślny. Rho jest dla V2.
    score_model: Literal["independent", "dixon_coles"] = "independent"
    derived_families: list[Literal["result", "btts"]] = Field(default_factory=list)
    decision_rule: DrawBandRule | None = None

    @model_validator(mode="after")
    def _validate_chrono_split(self) -> FutureEventsRunConfig:
        if self.split is None:
            return self
        if self.date_to is None:
            raise ValueError("date_to is required when split is set")
        if self.split.validation_from is None and self.fixed_epochs is None:
            raise ValueError(
                "fixed_epochs is required when validation_from is omitted")
        validation_from = self.split.validation_from
        calibration_from = self.split.calibration_from
        if validation_from is None or calibration_from is None:
            return self
        if not validation_from < calibration_from < self.date_to:
            raise ValueError(
                "validation_from must be before calibration_from "
                "and calibration_from must be before date_to")
        return self

    @model_validator(mode="after")
    def _validate_optional_inputs(self) -> FutureEventsRunConfig:
        if (
                self.calibration == "temperature_isotonic"
                and self.task_type != "btts"):
            raise ValueError(
                "temperature_isotonic calibration requires "
                "task_type='btts'")
        if self.calibration != "none":
            calibration_from = (
                self.split.calibration_from if self.split else None)
            if calibration_from is None:
                raise ValueError(
                    "calibration requires split.calibration_from")
        if self.context_params is None and any(
                _static_column_needs_context(column)
                for column in self.static_feature_columns):
            raise ValueError(
                "static feature columns containing '_ctx_' "
                "require context_params")
        if self.goal_anchor and self.task_type != "goals_poisson":
            raise ValueError(
                "goal_anchor requires task_type='goals_poisson'")
        if self.goal_anchor and self.context_params is None:
            raise ValueError("goal_anchor requires context_params")
        _validate_derived_families(
            self.task_type,
            list(self.derived_families),
            self.events)
        _validate_decision_rule(
            self.task_type,
            list(self.derived_families),
            self.decision_rule)
        if self.score_model != "dixon_coles":
            return self
        if self.task_type != "goals_poisson":
            raise ValueError(
                "score_model='dixon_coles' requires "
                "task_type='goals_poisson'")
        calibration_from = (
            self.split.calibration_from if self.split else None)
        if calibration_from is None:
            raise ValueError(
                "dixon_coles requires split.calibration_from")
        return self


class MatchupInput(BaseModel):
    """Input identifying a future football matchup."""

    home_team_id: int
    away_team_id: int
    league_id: int | None = None
    season_id: int | None = None
    as_of_date: date
    match_id: int | None = None

    @field_validator("as_of_date", mode="before")
    @classmethod
    def _coerce_as_of_date(cls, value: Any) -> date:
        # game_date z MySQL ma godzinę kickoffu — bierzemy dzień kalendarzowy
        if isinstance(value, datetime):
            return value.date()
        if hasattr(value, "to_pydatetime"):
            return value.to_pydatetime().date()
        if hasattr(value, "date") and not isinstance(value, date):
            return value.date()
        return value

    @model_validator(mode="after")
    def _validate_team_pair(self) -> MatchupInput:
        if self.home_team_id == self.away_team_id:
            raise ValueError("home_team_id and away_team_id must differ")
        return self


@dataclass(frozen=True)
class SequenceBatch:
    """Dual team sequences, static features and an optional log-anchor."""

    X_home: np.ndarray
    X_away: np.ndarray
    X_static: np.ndarray
    league_ids: np.ndarray | None = None
    # Log średniej ligowej gospodarza i gościa, obok statyk.
    log_anchor: np.ndarray | None = None

    def __post_init__(self) -> None:
        if self.X_home.ndim != 3 or self.X_away.ndim != 3:
            raise ValueError("Team sequence arrays must be three-dimensional")
        if self.X_static.ndim != 2:
            raise ValueError("Static feature array must be two-dimensional")
        batch_sizes = {
            self.X_home.shape[0],
            self.X_away.shape[0],
            self.X_static.shape[0]
        }
        if len(batch_sizes) != 1:
            raise ValueError("All sequence batch inputs must have equal size")
        if self.league_ids is not None:
            if not isinstance(self.league_ids, np.ndarray):
                raise ValueError("league_ids must be a numpy array")
            if self.league_ids.ndim != 1:
                raise ValueError("league_ids must be one-dimensional")
            if self.league_ids.shape[0] != self.X_home.shape[0]:
                raise ValueError(
                    "league_ids length must match the sequence batch size")
        if self.log_anchor is None:
            return
        if not isinstance(self.log_anchor, np.ndarray):
            raise ValueError("log_anchor must be a numpy array")
        if self.log_anchor.ndim != 2 or self.log_anchor.shape[1] != 2:
            raise ValueError("log_anchor must have shape (n, 2)")
        if self.log_anchor.shape[0] != self.X_home.shape[0]:
            raise ValueError(
                "log_anchor length must match the sequence batch size")


@dataclass(frozen=True)
class ResultPrediction:
    """Calibrated 1X2 probabilities from the result classifier."""

    p_home: float
    p_draw: float
    p_away: float


@dataclass(frozen=True)
class BttsPrediction:
    """Calibrated both-teams-to-score probabilities."""

    p_yes: float
    p_no: float


@dataclass(frozen=True)
class GoalsPoissonPrediction:
    """Poisson lambdas, score markets and an optional Dixon-Coles rho."""

    lambda_home: float
    lambda_away: float
    score_matrix: np.ndarray
    total_buckets: dict[str, float]
    over_25: float
    under_25: float
    top_exact_scores: list[tuple[str, float]]
    dixon_coles_rho: float | None = None


@dataclass(frozen=True)
class PredictionWriteRow:
    """One event probability prepared for prediction persistence."""

    match_id: int
    model_id: int
    event_id: int
    value: float
    is_final: bool = False


def load_model_config(path: Path) -> ModelRunConfig | FutureEventsRunConfig:
    """Load and validate a model config JSON file."""
    config_path = Path(path)
    if not config_path.is_file():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with config_path.open(encoding="utf-8") as handle:
        raw = json.load(handle)
    if "artifact_path" in raw and "artifact_dir" not in raw:
        raw["artifact_dir"] = raw.pop("artifact_path")
    if "artifact_dir" not in raw or not raw["artifact_dir"]:
        raise ValueError("artifact_path must not be empty")
    if not raw.get("output_columns"):
        raise ValueError("output_columns must not be empty")
    future_tasks = {"result", "btts", "goals_poisson"}
    config_class = (
        FutureEventsRunConfig
        if raw.get("task_type") in future_tasks else ModelRunConfig)
    config = config_class.model_validate(raw)
    config.config_path = config_path
    # sport_id modelu musi trafić do feature buildera (filtr wierszy)
    if config.feature_config.sport_id is None:
        config.feature_config = config.feature_config.model_copy(
            update={"sport_id": config.sport_id})
    return config
