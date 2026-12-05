"""Assemble neural-net inputs for future-event models."""

from __future__ import annotations

from typing import Any

import numpy as np

from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import SequenceBatch


def model_inputs(
        batch: SequenceBatch,
        config: FutureEventsRunConfig,
        league_vocab: list[int] | None) -> list[np.ndarray]:
    """Return home, away and static arrays, plus optional extras.

    A league index is appended when ``league_embedding_dim`` is
    positive. ``log_anchor`` is appended last when ``goal_anchor``
    is set. A missing vocabulary, league-id column or anchor is an
    error in that mode, so an input cannot be dropped silently.
    """
    inputs = [batch.X_home, batch.X_away, batch.X_static]
    if config.league_embedding_dim > 0:
        if league_vocab is None:
            raise ValueError(
                "league_vocab is required when league_embedding_dim > 0")
        if batch.league_ids is None:
            raise ValueError(
                "league_ids is required when league_embedding_dim > 0")
        inputs.append(league_indexes(batch.league_ids, league_vocab))
    if not config.goal_anchor:
        return inputs
    if batch.log_anchor is None:
        raise ValueError(
            "log_anchor is required when goal_anchor is true")
    inputs.append(batch.log_anchor)
    return inputs


def build_league_vocab(league_ids: np.ndarray) -> list[int]:
    """Return sorted unique league ids from a training window."""
    unique = np.unique(np.asarray(league_ids))
    return [int(league_id) for league_id in unique]


def league_indexes(
        league_ids: np.ndarray,
        vocab: list[int]) -> np.ndarray:
    """Map league ids to 1-based indexes with shape ``(n, 1)``.

    A league missing from ``vocab`` becomes 0. The ``int32`` column
    matches the planned embedding input of shape ``(1,)``.
    """
    raw = np.asarray(league_ids).reshape(-1)
    positions: dict[int, int] = {}
    for index, league_id in enumerate(vocab, start=1):
        positions.setdefault(int(league_id), index)
    mapped = np.zeros(raw.shape[0], dtype=np.int32)
    for row, league_id in enumerate(raw):
        mapped[row] = positions.get(int(league_id), 0)
    return mapped.reshape(-1, 1)


def recency_sample_weights(
        dates: np.ndarray,
        reference: np.datetime64,
        half_life_days: int) -> np.ndarray:
    """Return mean-one weights that halve every ``half_life_days``.

    Age is the number of days before ``reference``. The raw weight is
    ``0.5 ** (age_days / half_life_days)``. Dividing by the mean keeps
    a weighted loss on the same scale as an unweighted fit.
    """
    if half_life_days < 1:
        raise ValueError("half_life_days must be at least 1")
    stamps = np.asarray(dates, dtype="datetime64[ns]")
    if stamps.ndim != 1:
        raise ValueError("dates must be one-dimensional")
    if stamps.size == 0:
        raise ValueError("dates must not be empty")
    origin = np.datetime64(reference, "ns")
    if np.isnat(stamps).any() or np.isnat(origin):
        raise ValueError("dates and reference must be valid datetimes")
    age_days = (origin - stamps) / np.timedelta64(1, "D")
    age_days = np.asarray(age_days, dtype=np.float64)
    raw = np.power(0.5, age_days / float(half_life_days))
    return raw / np.mean(raw)


def sequence_normalization_layer(train_sequences: np.ndarray) -> Any:
    """Fit one feature-wise normalization layer on training steps.

    ``train_sequences`` is ``concatenate([X_home, X_away])`` from the
    training window. Every timestep of both branches is one sample, so
    the two LSTMs share a single feature mean and variance. The layer
    is Keras ``Normalization``, which loads without custom objects.
    """
    sequences = np.asarray(train_sequences)
    if sequences.ndim < 2:
        raise ValueError("train_sequences must include a feature axis")
    try:
        from tensorflow import keras
    except ImportError as exc:
        raise RuntimeError(
            "TensorFlow is required for sequence normalization") from exc
    # Oś cech jest ostatnia; kroki czasu obu gałęzi wchodzą do adapt.
    samples = sequences.reshape(-1, sequences.shape[-1])
    layer = keras.layers.Normalization(
        axis=-1, name="sequence_normalization")
    layer.adapt(samples)
    return layer
