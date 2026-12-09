from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trading_journal.market import normalized_price, outcome
from trading_journal.simulation import simulate


def test_split_return_requires_final_fresh_inputs():
    observation = dict(observation_id="one", calendar="XNYS", session="2026-01-02", price="100", quote_unit="USD")
    history = dict(provider="fixture", adjustment="split", adjustment_evidence="paired_raw_split",
                   fetched_at="2026-01-06T12:00:00Z", quote_unit="USD",
                   bars=[dict(session="2026-01-02", close="50", raw_close="100"),
                         dict(session="2026-01-05", close="55", raw_close="55")])
    now = datetime(2026, 1, 6, 12, tzinfo=timezone.utc)
    result = outcome(observation, history, 1, now=now)
    assert Decimal(result["return_pct"]) == 10
    assert outcome(observation, history, 1, now=now) == result
    history["fetched_at"] = "2026-01-05T20:00:00Z"
    assert outcome(observation, history, 1, now=now)["eligibility"] == "pending"
    history["fetched_at"] = "2026-01-06T12:00:00Z"
    history["bars"][1]["session"] = "2026-01-06"
    assert outcome(observation, history, 1, now=now)["eligibility"] == "missing_data"


def proposal(direction="long", **overrides):
    return dict(dict(proposal_id="p1", calendar="XNYS", date="2026-01-02", direction=direction,
                     quote_unit="USD", instrument_id="fixture:ABC",
                     entry_price="10", stop_price="8" if direction == "long" else "12",
                     target_price="15" if direction == "long" else "5", entry_boundary="11" if direction == "long" else "9",
                     trigger_type="stop", trigger_expiry="2026-01-12", max_holding_days="3"), **overrides)


def history(bars):
    return dict(provider="fixture", quote_unit="USD", adjustment="split", adjustment_evidence="fixture", proposal_factor="1",
                bars=[dict(session=d, open=o, high=h, low=lo, close=c, completed=True) for d,o,h,lo,c in bars])


@pytest.mark.parametrize("direction,bar,expected", [
    ("long", ("2026-01-06", "5", "6", "4", "5"), "-2.5"),
    ("short", ("2026-01-06", "15", "16", "14", "15"), "-2.5")])
def test_existing_position_gaps_exit_at_open(direction, bar, expected):
    data = history([("2026-01-05", "10", "10.5", "9.5", "10"), bar])
    result = simulate(proposal(direction), data)
    assert result["status"] == "stopped"
    assert result["realized_r"] == expected


def test_outside_entry_boundary_never_fills():
    result = simulate(proposal(), history([("2026-01-05", "12", "13", "11", "12")]))
    assert result["status"] == "pending"
    assert "fill_price" not in result


def test_pre_event_exit_without_event_bar():
    result = simulate(proposal(catalyst_date="2026-01-06", exit_before_catalyst="yes"),
                      history([("2026-01-05", "10", "11", "9", "10.6")]))
    assert result["status"] == "catalyst_exit"
    assert result["exit_session"] == "2026-01-05"


def test_pence_conversion():
    assert normalized_price("1234", "GBp") == Decimal("12.34")
