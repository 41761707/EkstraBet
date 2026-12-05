"""Focused tests for future prediction mapping and persistence."""

from __future__ import annotations

from unittest.mock import MagicMock
from unittest.mock import patch

import numpy as np

from models.pipeline.core.config import BttsPrediction
from models.pipeline.core.config import GoalsPoissonPrediction
from models.pipeline.core.config import PredictionWriteRow
from models.pipeline.core.config import ResultPrediction
from models.pipeline.persistence.prediction_writer import (
    map_predictions_to_rows,
    write_predictions)
from models.pipeline.prediction.decision_rules import DrawBandRule


def _event_ids() -> dict[str, int]:
    keys = [
        "result_home", "result_draw", "result_away",
        "btts_yes", "btts_no",
        "goals_0", "goals_1", "goals_2", "goals_3",
        "goals_4", "goals_5", "goals_6_plus",
        "over_25", "under_25"
    ]
    mapping = {key: index + 1 for index, key in enumerate(keys)}
    labels = ["0", "1", "2", "3", "4", "5+"]
    next_id = len(mapping) + 1
    for home in labels:
        for away in labels:
            mapping[f"exact:{home}:{away}"] = next_id
            next_id += 1
    return mapping


def _prediction() -> dict[str, object]:
    matrix = np.zeros((6, 6), dtype=float)
    matrix[2, 1] = 0.7
    matrix[0, 0] = 0.3
    return {
        "result": ResultPrediction(0.8, 0.1, 0.1),
        "btts": BttsPrediction(0.7, 0.3),
        "goals_poisson": GoalsPoissonPrediction(
            lambda_home=2.0,
            lambda_away=1.0,
            score_matrix=matrix,
            total_buckets={
                "0": 0.1,
                "1": 0.1,
                "2": 0.1,
                "3": 0.5,
                "4": 0.1,
                "5": 0.05,
                "6+": 0.05
            },
            over_25=0.7,
            under_25=0.3,
            top_exact_scores=[("2:1", 0.7)])
    }


def test_mapping_selects_exact_from_poisson_not_result() -> None:
    event_ids = _event_ids()
    rows = map_predictions_to_rows(
        100,
        _prediction(),
        {"result": 10, "btts": 11, "goals_poisson": 12},
        event_ids,
        select_finals=True)
    final_ids = {row.event_id for row in rows if row.is_final}

    assert event_ids["result_home"] in final_ids
    assert event_ids["exact:2:1"] in final_ids
    assert event_ids["exact:0:0"] not in final_ids
    assert len(final_ids) == 5


def test_mapping_supports_partial_result_family() -> None:
    rows = map_predictions_to_rows(
        100,
        {"result": ResultPrediction(0.5, 0.3, 0.2)},
        {"result": 10},
        {
            "result_home": 1,
            "result_draw": 2,
            "result_away": 3
        },
        select_finals=False)

    assert [row.event_id for row in rows] == [1, 2, 3]
    assert all(not row.is_final for row in rows)


def test_writer_converts_probability_to_percentage_and_upserts_final() -> None:
    cursor = MagicMock()
    cursor.lastrowid = 321
    connection = MagicMock()
    connection.cursor.return_value = cursor
    rows = [
        PredictionWriteRow(
            match_id=100,
            model_id=10,
            event_id=1,
            value=0.625,
            is_final=True)
    ]

    written = write_predictions(rows, connection)

    assert written == 1
    prediction_call = cursor.execute.call_args_list[0]
    assert "ON DUPLICATE KEY UPDATE" in prediction_call.args[0]
    assert prediction_call.args[1] == (100, 1, 10, 62.5)
    clear_call = cursor.execute.call_args_list[1]
    assert "DELETE" in clear_call.args[0]
    assert "final_predictions" in clear_call.args[0]
    assert clear_call.args[1] == (100, 10, 1)
    final_call = cursor.execute.call_args_list[2]
    assert "final_predictions" in final_call.args[0]
    assert "INSERT" in final_call.args[0]
    assert final_call.args[1] == (321,)
    connection.commit.assert_not_called()


def test_writer_commits_the_connection_it_opens() -> None:
    cursor = MagicMock()
    cursor.lastrowid = 1
    connection = MagicMock()
    connection.cursor.return_value = cursor
    manager = MagicMock()
    manager.__enter__.return_value = connection
    manager.__exit__.return_value = False
    rows = [
        PredictionWriteRow(
            match_id=100,
            model_id=10,
            event_id=1,
            value=0.5,
            is_final=True)
    ]
    with patch(
            "models.pipeline.persistence.prediction_writer."
            "get_db_connection",
            return_value=manager):
        written = write_predictions(rows)
    assert written == 1
    connection.commit.assert_called_once()


def test_writer_clears_stale_family_finals_before_selecting_new() -> None:
    cursor = MagicMock()
    cursor.lastrowid = 0
    cursor.fetchone.side_effect = [{"id": 11}, {"id": 12}, {"id": 13}]
    connection = MagicMock()
    connection.cursor.return_value = cursor
    rows = [
        PredictionWriteRow(100, 10, 1, 0.2, False),
        PredictionWriteRow(100, 10, 2, 0.7, True),
        PredictionWriteRow(100, 10, 3, 0.1, False)
    ]

    write_predictions(rows, connection)

    sql_statements = [call.args[0] for call in cursor.execute.call_args_list]
    clear_calls = [
        call for call in cursor.execute.call_args_list
        if "DELETE" in call.args[0] and "final_predictions" in call.args[0]
    ]
    assert len(clear_calls) == 1
    assert clear_calls[0].args[1][:2] == (100, 10)
    assert set(clear_calls[0].args[1][2:]) == {1, 2, 3}
    insert_finals = [
        call for call in cursor.execute.call_args_list
        if "INSERT INTO final_predictions" in call.args[0]
    ]
    assert len(insert_finals) == 1
    assert insert_finals[0].args[1] == (12,)
    assert sum(1 for sql in sql_statements if "INSERT INTO predictions" in sql) == 3


def test_writer_keeps_sub_percent_when_values_are_already_percent() -> None:
    cursor = MagicMock()
    cursor.lastrowid = 1
    connection = MagicMock()
    connection.cursor.return_value = cursor
    rows = [
        PredictionWriteRow(
            match_id=100,
            model_id=10,
            event_id=234,
            value=0.4,
            is_final=False)
    ]

    write_predictions(rows, connection, values_are_percent=True)

    stored = cursor.execute.call_args_list[0].args[1][3]
    assert stored == 0.4


def _final_event_ids(
        prediction: dict[str, object],
        result_rule: DrawBandRule | None,
        select_finals: bool = True) -> set[int]:
    rows = map_predictions_to_rows(
        100,
        prediction,
        {"result": 10, "btts": 11, "goals_poisson": 12},
        _event_ids(),
        select_finals,
        result_rule)
    return {row.event_id for row in rows if row.is_final}


def test_mapping_marks_draw_inside_the_band_and_leaves_other_finals() -> None:
    event_ids = _event_ids()
    prediction = _prediction()
    prediction["result"] = ResultPrediction(0.42, 0.33, 0.25)
    rule = DrawBandRule(p_draw_min=0.30, max_home_away_gap=0.20)
    final_ids = _final_event_ids(prediction, rule)

    assert event_ids["result_draw"] in final_ids
    assert event_ids["result_home"] not in final_ids
    assert event_ids["btts_yes"] in final_ids
    assert event_ids["goals_3"] in final_ids
    assert event_ids["over_25"] in final_ids
    assert event_ids["exact:2:1"] in final_ids
    assert len(final_ids) == 5


def test_mapping_without_a_matching_rule_keeps_the_highest_result() -> None:
    event_ids = _event_ids()
    prediction = _prediction()
    prediction["result"] = ResultPrediction(0.40, 0.40, 0.20)
    outside = DrawBandRule(p_draw_min=0.30, max_home_away_gap=0.15)

    assert _final_event_ids(prediction, None) == _final_event_ids(
        prediction, outside)
    assert event_ids["result_home"] in _final_event_ids(prediction, None)
    assert event_ids["result_draw"] not in _final_event_ids(prediction, None)


def test_mapping_ignores_the_rule_when_finals_are_off() -> None:
    prediction = {"result": ResultPrediction(0.42, 0.33, 0.25)}
    rule = DrawBandRule(p_draw_min=0.30, max_home_away_gap=0.20)
    assert _final_event_ids(prediction, rule, select_finals=False) == set()
