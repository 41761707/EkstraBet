"""Daily publication onto configured system accounts."""

from __future__ import annotations

import inspect
import json
import unittest
from contextlib import ExitStack
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from typing import Iterator
from unittest.mock import MagicMock
from unittest.mock import patch

import pandas as pd

from backend.services import coupon_agent_config as agent_config
from backend.services import coupon_agent_service as service
from backend.services.coupon_agent_config import AgentSpec
from backend.services.coupon_agent_config import SelectorConfig
from backend.services.coupon_agent_service import CouponAgentServiceError
from backend.services.coupon_agent_service import publish_daily
from backend.services.tipster_service import TipsterUnprocessableError


_AS_OF = datetime(2026, 10, 25, 12, 0)
_DAY_START = datetime(2026, 10, 25, 0, 0)
_DAY_END = datetime(2026, 10, 26, 0, 0)
_ACCOUNT_ROW = {"user_id": 9, "username": "agent-kuponowy"}
_UNSET = object()

_FETCH = "backend.services.coupon_agent_service.fetch_candidates"
_BETS = "backend.services.coupon_agent_service.fetch_ready_bets"
_GATE = "backend.services.coupon_agent_service.ready_model_fingerprint"
_ACCOUNT = "backend.services.coupon_agent_service.get_by_username"
_SETS = (
    "backend.services.coupon_agent_service."
    "fetch_coupon_leg_sets_between")
_CREATE = "backend.services.coupon_agent_service.create_coupon_for_user"
_COUNT = (
    "backend.services.coupon_agent_service."
    "count_day_matches_with_odds")
_AGENTS = "backend.services.coupon_agent_config.AGENTS"
_NOW = "backend.services.coupon_agent_service._warsaw_now"
_LOGGER = "backend.services.coupon_agent_service"

_REASON_LIMIT = "Daily coupon limit already reached"
_REASON_UNFILLED = (
    "Daily coupon limit was not filled because no legal coupon remains")
_AKO_ONE_COUPON_MATCHES = 8
_AKO_BELOW_FLOOR_MATCHES = 7
_AKO_STILL_ONE_COUPON_MATCHES = 20
_SHORT_TWO_COUPON_MATCHES = 20


def _row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "match_id": 10,
        "event_id": 1,
        "model_id": 4,
        "bookmaker_id": 2,
        "odds": 1.8,
        "model_probability": 0.58,
        "kickoff": datetime(2026, 10, 26, 18, 0),
        "league_id": 7,
        "league_tier": 1,
        "event_family": "REZULTAT"}
    row.update(overrides)
    if "kickoff" not in overrides:
        match_id = int(row["match_id"])  # type: ignore[arg-type]
        row["kickoff"] = (
            datetime(2026, 10, 26, 18, 0)
            + timedelta(minutes=match_id))
    if "implied_probability" not in overrides:
        odds = float(row["odds"])  # type: ignore[arg-type]
        row["implied_probability"] = 1.0 / odds
    if "value_edge_pp" not in overrides:
        probability = float(row["model_probability"])  # type: ignore[arg-type]
        implied = float(row["implied_probability"])  # type: ignore[arg-type]
        row["value_edge_pp"] = (probability - implied) * 100.0
    return row


def _frame(
        rows: list[dict[str, object]] | None = None) -> pd.DataFrame:
    if rows is None:
        rows = [_row()]
    return pd.DataFrame(rows)


@contextmanager
def _patched(
        *,
        frame: pd.DataFrame | None = None,
        sets: list[frozenset[tuple[int, int]]] | None = None,
        account: object = _UNSET,
        account_side_effect: object = None,
        agents: list[AgentSpec] | None = None,
        create_return: dict[str, int] | None = None,
        create_side_effect: object = None,
        now: datetime | None = None,
        fingerprint: str | None = None,
        real_gate: bool = False,
        match_count: int = _AKO_ONE_COUPON_MATCHES) -> Iterator[
            dict[str, MagicMock]]:
    """Patch I/O around one ``publish_daily`` call."""
    if frame is None:
        frame = _frame()
    if sets is None:
        sets = []
    if now is None:
        now = _AS_OF
    if create_return is None and create_side_effect is None:
        create_return = {"id": 41}
    if account_side_effect is not None:
        account_patch = patch(
            _ACCOUNT, side_effect=account_side_effect)
    else:
        value = _ACCOUNT_ROW if account is _UNSET else account
        account_patch = patch(_ACCOUNT, return_value=value)
    if create_side_effect is not None:
        create_patch = patch(_CREATE, side_effect=create_side_effect)
    else:
        create_patch = patch(_CREATE, return_value=create_return)
    with ExitStack() as stack:
        fetch = stack.enter_context(patch(_FETCH, return_value=frame))
        bets = stack.enter_context(patch(_BETS, return_value=frame))
        if not real_gate:
            stack.enter_context(patch(_GATE, return_value=fingerprint))
        account_mock = stack.enter_context(account_patch)
        sets_mock = stack.enter_context(
            patch(_SETS, return_value=sets))
        create = stack.enter_context(create_patch)
        count = stack.enter_context(
            patch(_COUNT, return_value=match_count))
        if agents is not None:
            stack.enter_context(patch(_AGENTS, agents))
        stack.enter_context(patch(_NOW, return_value=now))
        yield {
            "fetch": fetch,
            "bets": bets,
            "account": account_mock,
            "sets": sets_mock,
            "create": create,
            "count": count}


class TestAgentConfig(unittest.TestCase):
    """The three seed accounts and day limits live in config."""

    def test_seed_lists_three_agents_and_selector_floors(self) -> None:
        self.assertEqual(
            [spec.username for spec in agent_config.AGENTS],
            ["agent-kuponowy", "agent-single", "agent-double"])
        ako = agent_config.AGENTS[0]
        self.assertEqual(ako.min_matches, agent_config.AKO_MIN_MATCHES)
        self.assertEqual(ako.limit_kind, "ako")
        self.assertEqual(ako.selector, agent_config.SelectorConfig())
        self.assertEqual(
            agent_config.SelectorConfig().min_combined_odds, 0.0)
        single = agent_config.AGENTS[1]
        self.assertEqual(
            single.min_matches, agent_config.SHORT_MIN_MATCHES)
        self.assertEqual(single.limit_kind, "short")
        single_cfg = single.selector
        self.assertIsNotNone(single_cfg)
        assert single_cfg is not None
        self.assertEqual(single_cfg.min_legs, 1)
        self.assertEqual(single_cfg.max_legs, 1)
        self.assertEqual(
            single_cfg.min_leg_odds, agent_config.SINGLE_MIN_ODDS)
        self.assertEqual(
            single_cfg.min_combined_odds, agent_config.SINGLE_MIN_ODDS)
        self.assertEqual(
            single_cfg.max_combined_odds, agent_config.MAX_COMBINED_ODDS)
        double = agent_config.AGENTS[2]
        self.assertEqual(
            double.min_matches, agent_config.SHORT_MIN_MATCHES)
        self.assertEqual(double.limit_kind, "short")
        double_cfg = double.selector
        self.assertIsNotNone(double_cfg)
        assert double_cfg is not None
        self.assertEqual(double_cfg.min_legs, 2)
        self.assertEqual(double_cfg.max_legs, 2)
        self.assertEqual(double_cfg.min_leg_odds, 1.50)
        self.assertEqual(
            double_cfg.min_combined_odds, agent_config.SINGLE_MIN_ODDS)
        self.assertEqual(
            double_cfg.max_combined_odds, agent_config.MAX_COMBINED_ODDS)

    def test_service_does_not_load_a_model(self) -> None:
        source = inspect.getsource(service)
        self.assertNotIn("joblib", source)
        self.assertNotIn("model.joblib", source)
        self.assertNotIn("predictor", source.lower())
        self.assertNotIn("BettingMetaPredictor", source)


class TestDailyCouponLimit(unittest.TestCase):
    """Coupon count follows the match table and never exceeds five."""

    def test_short_boundaries(self) -> None:
        limit = agent_config.daily_coupon_limit
        self.assertEqual(limit(3, "short"), 0)
        self.assertEqual(limit(4, "short"), 1)
        self.assertEqual(limit(19, "short"), 1)
        self.assertEqual(limit(20, "short"), 2)
        self.assertEqual(limit(49, "short"), 4)
        self.assertEqual(limit(50, "short"), 5)

    def test_ako_boundaries(self) -> None:
        limit = agent_config.daily_coupon_limit
        self.assertEqual(limit(7, "ako"), 0)
        self.assertEqual(limit(8, "ako"), 1)
        self.assertEqual(limit(39, "ako"), 1)
        self.assertEqual(limit(40, "ako"), 2)
        self.assertEqual(limit(119, "ako"), 4)
        self.assertEqual(limit(120, "ako"), 5)

    def test_hard_cap_and_invalid_input(self) -> None:
        limit = agent_config.daily_coupon_limit
        self.assertEqual(limit(200, "short"), 5)
        self.assertEqual(limit(200, "ako"), 5)
        with self.assertRaises(ValueError):
            limit(-1, "ako")
        with self.assertRaises(ValueError):
            limit(8, "combo")


class TestPublishHappyPath(unittest.TestCase):
    """A legal slip is stored through the shared coupon writer."""

    def test_publishes_one_unit_on_single_catalog_events(self) -> None:
        with _patched() as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(len(batch.reports), 1)
        report = batch.reports[0]
        self.assertEqual(report.username, "agent-kuponowy")
        self.assertEqual(report.status, "published")
        self.assertEqual(report.coupon_id, 41)
        self.assertEqual(report.coupon_ids, [41])
        self.assertEqual(report.candidate_count, 1)
        self.assertIsNone(report.skipped_reason)
        mocks["account"].assert_called_once_with("agent-kuponowy")
        mocks["count"].assert_called_once_with(_DAY_START, _DAY_END)
        mocks["fetch"].assert_called_once_with(_AS_OF)
        mocks["sets"].assert_called_once_with(9, _DAY_START, _DAY_END)
        mocks["create"].assert_called_once()
        self.assertEqual(mocks["create"].call_args.args[0], 9)
        request = mocks["create"].call_args.args[1]
        self.assertEqual(request["stake_input_mode"], "units")
        self.assertEqual(request["stake_units"], 1)
        self.assertNotIn("stake_amount", request)
        self.assertEqual(len(request["legs"]), 1)
        leg = request["legs"][0]
        self.assertEqual(leg["match_id"], 10)
        self.assertEqual(leg["event_ids"], [1])
        self.assertEqual(leg["source"], "catalog")
        self.assertEqual(leg["bookmaker_id"], 2)
        self.assertAlmostEqual(leg["odds"], 1.8)

    def test_price_below_one_and_a_half_is_no_bet(self) -> None:
        frame = _frame([
            _row(odds=1.49, model_probability=0.70)])
        with _patched(frame=frame) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(batch.reports[0].status, "no_bet")
        self.assertEqual(batch.reports[0].candidate_count, 1)
        mocks["create"].assert_not_called()

    def test_each_leg_of_a_combined_slip_has_one_event(self) -> None:
        frame = _frame([
            _row(match_id=10, odds=2.0, model_probability=0.55),
            _row(match_id=11, event_id=2, odds=2.0, model_probability=0.55)])
        with _patched(frame=frame) as mocks:
            publish_daily(_AS_OF, username="agent-kuponowy")
        legs = mocks["create"].call_args.args[1]["legs"]
        self.assertEqual(
            [leg["event_ids"] for leg in legs],
            [[1], [2]])
        for leg in legs:
            self.assertEqual(leg["source"], "catalog")

    def test_selector_override_replaces_stake_units(self) -> None:
        agents = [
            AgentSpec("agent-kuponowy", SelectorConfig(stake_units=2))]
        with _patched(agents=agents) as mocks:
            publish_daily(_AS_OF, username="agent-kuponowy")
        request = mocks["create"].call_args.args[1]
        self.assertEqual(request["stake_units"], 2)

    def test_aware_as_of_uses_warsaw_wall_time(self) -> None:
        """22:30 UTC is still the 25th in Warsaw. The pool uses now."""
        as_of = datetime(2026, 10, 24, 22, 30, tzinfo=timezone.utc)
        with _patched() as mocks:
            publish_daily(as_of, username="agent-kuponowy")
        mocks["fetch"].assert_called_once_with(_AS_OF)
        mocks["sets"].assert_called_once_with(9, _DAY_START, _DAY_END)


class TestPublishIdempotency(unittest.TestCase):
    """The day limit and used events stop a second identical slip."""

    def test_second_publish_does_not_insert_a_different_pool(self) -> None:
        frame = _frame([_row(match_id=50, event_id=3)])
        with _patched(
                frame=frame,
                sets=[frozenset({(99, 8)})]) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        report = batch.reports[0]
        self.assertEqual(report.status, "already_published")
        self.assertIsNone(report.coupon_id)
        self.assertEqual(report.coupon_ids, [])
        self.assertEqual(report.candidate_count, 0)
        self.assertEqual(report.skipped_reason, _REASON_LIMIT)
        mocks["fetch"].assert_not_called()
        mocks["create"].assert_not_called()

    def test_used_event_does_not_return_on_a_later_coupon(self) -> None:
        frame = _frame([
            _row(
                match_id=10,
                event_id=1,
                odds=2.40,
                model_probability=0.50),
            _row(
                match_id=11,
                event_id=2,
                odds=2.50,
                model_probability=0.48)])
        with _patched(
                frame=frame,
                sets=[frozenset({(10, 1)})],
                match_count=_SHORT_TWO_COUPON_MATCHES) as mocks:
            batch = publish_daily(_AS_OF, username="agent-single")
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertEqual(report.coupon_ids, [41])
        mocks["create"].assert_called_once()
        legs = mocks["create"].call_args.args[1]["legs"]
        self.assertEqual(legs[0]["match_id"], 11)
        self.assertEqual(legs[0]["event_ids"], [2])

    def test_same_match_may_return_with_another_event(self) -> None:
        frame = _frame([
            _row(
                match_id=10,
                event_id=1,
                odds=2.40,
                model_probability=0.55),
            _row(
                match_id=10,
                event_id=2,
                odds=2.50,
                model_probability=0.45)])
        with _patched(
                frame=frame,
                match_count=_SHORT_TWO_COUPON_MATCHES,
                create_side_effect=[{"id": 41}, {"id": 42}]) as mocks:
            batch = publish_daily(_AS_OF, username="agent-single")
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertEqual(report.coupon_ids, [41, 42])
        self.assertEqual(report.coupon_id, 42)
        self.assertEqual(mocks["create"].call_count, 2)
        first = mocks["create"].call_args_list[0].args[1]["legs"]
        second = mocks["create"].call_args_list[1].args[1]["legs"]
        self.assertEqual(first[0]["match_id"], 10)
        self.assertEqual(second[0]["match_id"], 10)
        self.assertNotEqual(first[0]["event_ids"], second[0]["event_ids"])

    def test_previous_day_as_of_does_not_insert_on_a_second_call(
            self) -> None:
        """created_at would be now, so a stale as_of must not write."""
        yesterday = datetime(2026, 10, 24, 12, 0)
        with _patched() as mocks:
            for _attempt in range(2):
                with self.assertRaises(CouponAgentServiceError) as ctx:
                    publish_daily(yesterday)
                self.assertEqual(
                    str(ctx.exception),
                    "as_of must fall on the current Warsaw day")
        mocks["create"].assert_not_called()
        mocks["fetch"].assert_not_called()


class TestPublishDayLimit(unittest.TestCase):
    """One run fills the day limit and never repeats an event."""

    def test_limit_two_writes_two_coupons_without_repeating_an_event(
            self) -> None:
        frame = _frame([
            _row(
                match_id=10,
                event_id=1,
                odds=2.40,
                model_probability=0.50),
            _row(
                match_id=11,
                event_id=2,
                odds=2.50,
                model_probability=0.48)])
        with _patched(
                frame=frame,
                match_count=_SHORT_TWO_COUPON_MATCHES,
                create_side_effect=[{"id": 41}, {"id": 42}]) as mocks:
            batch = publish_daily(_AS_OF, username="agent-single")
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertEqual(report.coupon_ids, [41, 42])
        self.assertEqual(report.coupon_id, 42)
        self.assertEqual(report.candidate_count, 2)
        self.assertEqual(mocks["create"].call_count, 2)
        used = []
        for call in mocks["create"].call_args_list:
            leg = call.args[1]["legs"][0]
            used.append((leg["match_id"], leg["event_ids"][0]))
        self.assertEqual(len(used), len(set(used)))

    def test_second_run_after_the_limit_is_already_published(self) -> None:
        with _patched(
                sets=[
                    frozenset({(10, 1)}),
                    frozenset({(11, 2)})],
                match_count=_SHORT_TWO_COUPON_MATCHES) as mocks:
            batch = publish_daily(_AS_OF, username="agent-single")
        report = batch.reports[0]
        self.assertEqual(report.status, "already_published")
        self.assertEqual(report.skipped_reason, _REASON_LIMIT)
        mocks["fetch"].assert_not_called()
        mocks["create"].assert_not_called()

    def test_single_with_three_matches_does_not_insert(self) -> None:
        with _patched(match_count=3) as mocks:
            batch = publish_daily(_AS_OF, username="agent-single")
        report = batch.reports[0]
        self.assertEqual(report.status, "no_bet")
        self.assertIsNone(report.skipped_reason)
        mocks["fetch"].assert_not_called()
        mocks["create"].assert_not_called()

    def test_ako_with_seven_matches_does_not_insert(self) -> None:
        with _patched(match_count=_AKO_BELOW_FLOOR_MATCHES) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        report = batch.reports[0]
        self.assertEqual(report.status, "no_bet")
        self.assertIsNone(report.skipped_reason)
        mocks["fetch"].assert_not_called()
        mocks["create"].assert_not_called()

    def test_ako_with_twenty_matches_still_writes_one_coupon(self) -> None:
        # Cztery mecze: AKO mieści trzy nogi 1.8, czwarty zostaje.
        # Przy limicie short=2 drugi kupon by wszedł; ako przy 20 daje 1.
        frame = _frame([
            _row(match_id=10, event_id=1),
            _row(match_id=11, event_id=2),
            _row(match_id=12, event_id=3),
            _row(match_id=13, event_id=4)])
        with _patched(
                frame=frame,
                match_count=_AKO_STILL_ONE_COUPON_MATCHES) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertEqual(report.coupon_ids, [41])
        mocks["create"].assert_called_once()
        legs = mocks["create"].call_args.args[1]["legs"]
        self.assertLess(len(legs), 4)

    def test_double_limit_two_keeps_two_legs_and_fresh_events(
            self) -> None:
        frame = _frame([
            _row(match_id=10, event_id=1),
            _row(match_id=11, event_id=2),
            _row(match_id=12, event_id=3),
            _row(match_id=13, event_id=4)])
        with _patched(
                frame=frame,
                match_count=_SHORT_TWO_COUPON_MATCHES,
                create_side_effect=[{"id": 41}, {"id": 42}]) as mocks:
            batch = publish_daily(_AS_OF, username="agent-double")
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertEqual(report.coupon_ids, [41, 42])
        self.assertEqual(mocks["create"].call_count, 2)
        used: list[tuple[int, int]] = []
        for call in mocks["create"].call_args_list:
            legs = call.args[1]["legs"]
            self.assertEqual(len(legs), 2)
            for leg in legs:
                self.assertEqual(len(leg["event_ids"]), 1)
                used.append((leg["match_id"], leg["event_ids"][0]))
        self.assertEqual(len(used), 4)
        self.assertEqual(len(used), len(set(used)))

    def test_min_matches_blocks_when_limit_kind_would_play(self) -> None:
        agents = [
            AgentSpec(
                "agent-kuponowy",
                min_matches=10,
                limit_kind="short")]
        with _patched(
                agents=agents,
                match_count=_AKO_ONE_COUPON_MATCHES) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(batch.reports[0].status, "no_bet")
        mocks["fetch"].assert_not_called()
        mocks["create"].assert_not_called()

    def test_unfilled_limit_keeps_the_existing_coupon(self) -> None:
        frame = _frame([
            _row(
                match_id=10,
                event_id=1,
                odds=2.40,
                model_probability=0.50)])
        with _patched(
                frame=frame,
                sets=[frozenset({(10, 1)})],
                match_count=_SHORT_TWO_COUPON_MATCHES) as mocks:
            batch = publish_daily(_AS_OF, username="agent-single")
        report = batch.reports[0]
        self.assertEqual(report.status, "already_published")
        self.assertEqual(report.skipped_reason, _REASON_UNFILLED)
        self.assertEqual(report.candidate_count, 1)
        mocks["create"].assert_not_called()

    def test_dry_run_logs_every_slip_and_does_not_insert(self) -> None:
        frame = _frame([
            _row(
                match_id=10,
                event_id=1,
                odds=2.40,
                model_probability=0.50),
            _row(
                match_id=11,
                event_id=2,
                odds=2.50,
                model_probability=0.48)])
        with _patched(
                frame=frame,
                match_count=_SHORT_TWO_COUPON_MATCHES) as mocks:
            with self.assertLogs(_LOGGER, level="INFO") as captured:
                batch = publish_daily(
                    _AS_OF, username="agent-single", dry_run=True)
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertIsNone(report.coupon_id)
        self.assertEqual(report.coupon_ids, [])
        mocks["create"].assert_not_called()
        text = "\n".join(captured.output)
        self.assertIn("10:1@2.4", text)
        self.assertIn("11:2@2.5", text)


class TestPublishAgents(unittest.TestCase):
    """Each configured username is an independent account."""

    def test_two_agents_insert_two_coupons_from_one_pool(self) -> None:
        def _account(username: str) -> dict[str, object]:
            if username == "agent-drugi":
                return {"user_id": 10, "username": username}
            return {"user_id": 9, "username": username}

        agents = [
            AgentSpec("agent-kuponowy"),
            AgentSpec("agent-drugi")]
        with _patched(
                agents=agents,
                account_side_effect=_account,
                create_side_effect=[{"id": 41}, {"id": 42}]) as mocks:
            batch = publish_daily(_AS_OF)
        self.assertEqual(
            [report.status for report in batch.reports],
            ["published", "published"])
        self.assertEqual(
            [report.coupon_id for report in batch.reports],
            [41, 42])
        self.assertEqual(mocks["fetch"].call_count, 1)
        self.assertEqual(mocks["account"].call_count, 2)
        self.assertEqual(
            [call.args[0] for call in mocks["sets"].call_args_list],
            [9, 10])
        self.assertEqual(
            [call.args[0] for call in mocks["create"].call_args_list],
            [9, 10])

    def test_batch_skips_a_missing_user_and_publishes_the_rest(
            self) -> None:
        def _account(username: str) -> dict[str, object] | None:
            if username == "agent-kuponowy":
                return None
            return {"user_id": 10, "username": username}

        agents = [
            AgentSpec("agent-kuponowy"),
            AgentSpec("agent-drugi")]
        with _patched(
                agents=agents,
                account_side_effect=_account) as mocks:
            batch = publish_daily(_AS_OF)
        self.assertEqual(batch.reports[0].status, "missing_user")
        self.assertEqual(
            batch.reports[0].skipped_reason,
            "System user agent-kuponowy is missing")
        self.assertEqual(batch.reports[1].status, "published")
        self.assertEqual(batch.reports[1].coupon_id, 41)
        mocks["create"].assert_called_once()
        self.assertEqual(mocks["create"].call_args.args[0], 10)

    def test_named_missing_user_raises_and_does_not_insert(self) -> None:
        with _patched(account=None) as mocks:
            with self.assertRaises(CouponAgentServiceError) as ctx:
                publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(
            str(ctx.exception),
            "System user agent-kuponowy is missing")
        mocks["create"].assert_not_called()
        mocks["fetch"].assert_not_called()

    def test_unknown_username_raises_before_lookup(self) -> None:
        with _patched() as mocks:
            with self.assertRaises(CouponAgentServiceError) as ctx:
                publish_daily(_AS_OF, username="not-an-agent")
        self.assertEqual(
            str(ctx.exception),
            "Unknown coupon agent not-an-agent")
        mocks["account"].assert_not_called()
        mocks["create"].assert_not_called()


class TestPublishDryRunAndNoBet(unittest.TestCase):
    """Dry-run and an empty legal pool never insert."""

    def test_dry_run_logs_legs_and_does_not_insert(self) -> None:
        with _patched() as mocks:
            with self.assertLogs(_LOGGER, level="INFO") as captured:
                batch = publish_daily(
                    _AS_OF, username="agent-kuponowy", dry_run=True)
        report = batch.reports[0]
        self.assertEqual(report.status, "published")
        self.assertIsNone(report.coupon_id)
        self.assertEqual(report.candidate_count, 1)
        mocks["create"].assert_not_called()
        text = "\n".join(captured.output)
        self.assertIn("dry_run=True", text)
        self.assertIn("score=", text)
        self.assertIn("10:1@1.8", text)

    def test_empty_pool_is_no_bet(self) -> None:
        with _patched(frame=pd.DataFrame()) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        report = batch.reports[0]
        self.assertEqual(report.status, "no_bet")
        self.assertIsNone(report.coupon_id)
        self.assertEqual(report.candidate_count, 0)
        self.assertIsNone(report.skipped_reason)
        mocks["create"].assert_not_called()

    def test_selector_rejection_is_no_bet_without_insert(self) -> None:
        frame = _frame([
            _row(odds=1.40, model_probability=0.70)])
        with _patched(frame=frame) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(batch.reports[0].status, "no_bet")
        self.assertEqual(batch.reports[0].candidate_count, 1)
        mocks["create"].assert_not_called()

    def test_coupon_writer_errors_propagate(self) -> None:
        error = TipsterUnprocessableError("Odds must be at least 1.01")
        with _patched(create_side_effect=error) as mocks:
            with self.assertRaises(TipsterUnprocessableError) as ctx:
                publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertIs(ctx.exception, error)
        mocks["create"].assert_called_once()

    def test_second_coupon_write_error_keeps_the_first_insert(
            self) -> None:
        error = TipsterUnprocessableError("Odds must be at least 1.01")
        frame = _frame([
            _row(
                match_id=10,
                event_id=1,
                odds=2.40,
                model_probability=0.50),
            _row(
                match_id=11,
                event_id=2,
                odds=2.50,
                model_probability=0.48)])
        with _patched(
                frame=frame,
                match_count=_SHORT_TWO_COUPON_MATCHES,
                create_side_effect=[{"id": 41}, error]) as mocks:
            with self.assertRaises(TipsterUnprocessableError) as ctx:
                publish_daily(_AS_OF, username="agent-single")
        self.assertIs(ctx.exception, error)
        self.assertEqual(mocks["create"].call_count, 2)
        first = mocks["create"].call_args_list[0].args[1]["legs"]
        self.assertEqual(first[0]["match_id"], 10)

    def test_as_of_must_be_a_datetime(self) -> None:
        with _patched() as mocks:
            with self.assertRaises(ValueError):
                publish_daily(date(2026, 10, 25))  # type: ignore[arg-type]
        mocks["fetch"].assert_not_called()
        mocks["account"].assert_not_called()


_DIGEST = "ab" * 32


class TestVerdictPool(unittest.TestCase):
    """A ready artifact replaces the baseline. A bad report does not."""

    def test_ready_digest_reads_bet_rows_and_keeps_the_stake(self) -> None:
        with _patched(fingerprint=_DIGEST) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(batch.reports[0].status, "published")
        mocks["fetch"].assert_not_called()
        mocks["bets"].assert_called_once_with(_DIGEST, _AS_OF)
        request = mocks["create"].call_args.args[1]
        self.assertEqual(request["stake_units"], 1.0)

    def test_missing_digest_does_not_read_verdicts(self) -> None:
        with _patched() as mocks:
            publish_daily(_AS_OF, username="agent-kuponowy")
        mocks["fetch"].assert_called_once()
        mocks["bets"].assert_not_called()

    def test_allow_unready_reads_bet_rows_when_the_gate_fails(self) -> None:
        with self._artifact(
                {"brier": 0.9, "reliability": 0.01, "roi": 0.1},
                {"model_fingerprint": _DIGEST}) as mocks:
            batch = publish_daily(
                _AS_OF, username="agent-kuponowy", allow_unready=True)
        self.assertEqual(batch.reports[0].status, "published")
        mocks["fetch"].assert_not_called()
        mocks["bets"].assert_called_once_with(_DIGEST, _AS_OF)

    def test_failed_gate_ignores_an_older_digest(self) -> None:
        with self._artifact(
                {"brier": 0.9, "reliability": 0.01, "roi": 0.1},
                {"model_fingerprint": _DIGEST}) as mocks:
            batch = publish_daily(_AS_OF, username="agent-kuponowy")
        self.assertEqual(batch.reports[0].status, "published")
        mocks["fetch"].assert_called_once()
        mocks["bets"].assert_not_called()

    def test_broken_metrics_json_still_publishes(self) -> None:
        with TemporaryDirectory() as raw:
            directory = Path(raw)
            (directory / "metrics.json").write_text("{", encoding="utf-8")
            (directory / "meta.json").write_text(
                json.dumps({"model_fingerprint": _DIGEST}),
                encoding="utf-8")
            with patch.object(
                    agent_config,
                    "BETTING_ARTIFACT_DIR",
                    directory), _patched(real_gate=True) as mocks:
                batch = publish_daily(
                    _AS_OF, username="agent-kuponowy")
        self.assertEqual(batch.reports[0].status, "published")
        mocks["fetch"].assert_called_once()
        mocks["bets"].assert_not_called()
        mocks["create"].assert_called_once()

    def _artifact(
            self,
            metrics: dict[str, float],
            meta: dict[str, str]) -> Iterator[dict[str, MagicMock]]:
        """Point the real gate at one temporary report."""
        # Kontekst ma żyć przez cały publish, więc katalog kasujemy
        # dopiero po wyjściu z menedżera.
        holder = TemporaryDirectory()
        directory = Path(holder.name)
        (directory / "metrics.json").write_text(
            json.dumps(metrics),
            encoding="utf-8")
        (directory / "meta.json").write_text(
            json.dumps(meta),
            encoding="utf-8")

        @contextmanager
        def _open() -> Iterator[dict[str, MagicMock]]:
            try:
                with patch.object(
                        agent_config,
                        "BETTING_ARTIFACT_DIR",
                        directory), _patched(real_gate=True) as mocks:
                    yield mocks
            finally:
                holder.cleanup()

        return _open()
