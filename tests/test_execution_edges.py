from datetime import datetime, timezone
from decimal import Decimal

import pytest

from trading_journal.market import Instrument, calendar, eligible_session, finalization_at
from trading_journal.providers import yahoo_split_basis
from trading_journal.schedule import decision
from trading_journal.simulation import simulate
from test_market_execution import history, proposal


@pytest.mark.parametrize("direction,trigger,opening,closing,expected", [
    ("long", "stop", "10.5", "11", "0.2"),
    ("short", "stop", "9.5", "9", "0.2"),
    ("long", "limit", "9", "9.5", "0.5"),
    ("short", "limit", "11", "10.5", "0.5")])
def test_gap_entry_r_uses_actual_fill(direction, trigger, opening, closing, expected):
    high = str(max(Decimal(opening), Decimal(closing)) + Decimal("0.1"))
    low = str(min(Decimal(opening), Decimal(closing)) - Decimal("0.1"))
    result = simulate(proposal(direction, trigger_type=trigger, max_holding_days="1"),
                      history([("2026-01-05", opening, high, low, closing)]))
    assert result["fill_price"] == opening
    assert result["realized_r"] == expected


def test_close_confirmation_waits_for_next_open():
    data = history([("2026-01-05", "10", "11.5", "9", "11"),
                    ("2026-01-06", "10.5", "11.5", "10", "11")])
    result = simulate(proposal(trigger_type="close_confirmed", max_holding_days="1"), data)
    assert result["entry_session"] == "2026-01-06"
    assert result["fill_price"] == "10.5"
    assert result["realized_r"] == "0.2"


def test_same_bar_stop_wins_and_records_ambiguity():
    result = simulate(proposal(), history([("2026-01-05", "10", "16", "7", "11")]))
    assert result["status"] == "stopped"
    assert result["ambiguity"] is True


@pytest.mark.parametrize("exchange,created,expected", [
    ("XNYS", "2026-01-16", "2026-01-20"),
    ("XETR", "2026-04-02", "2026-04-07"),
    ("XLON", "2026-05-01", "2026-05-05")])
def test_holiday_offsets(exchange, created, expected):
    assert eligible_session(created, exchange).date().isoformat() == expected


def test_half_day_and_dst_finalization():
    assert calendar("XNYS").session_close("2026-11-27").hour == 18
    assert finalization_at("2026-11-27", "XNYS").astimezone(timezone.utc).isoformat() == "2026-11-28T11:00:00+00:00"
    assert finalization_at("2026-03-06", "XNYS").astimezone(timezone.utc).hour == 11
    assert finalization_at("2026-03-09", "XNYS").astimezone(timezone.utc).hour == 10


@pytest.mark.parametrize("numerator,denominator,adjusted,raw", [(2, 1, "50", "100"), (1, 10, "100", "10")])
def test_yahoo_explicit_forward_and_reverse_splits(numerator, denominator, adjusted, raw):
    bars = [{"session": "2026-01-02", "close": adjusted}]
    data = {"events": {"splits": {"one": {"date": int(datetime(2026,1,5,9,tzinfo=timezone.utc).timestamp()), "numerator": numerator, "denominator": denominator}}}}
    instrument = Instrument("fixture", "ABC.DE", "XETR", "EUR", "EUR")
    assert yahoo_split_basis(bars, data, instrument, fetched_at=datetime(2026,1,6,tzinfo=timezone.utc), requested_end="2026-01-07")
    assert Decimal(bars[0]["raw_close"]) == Decimal(raw)


def test_missing_yahoo_actions_remain_uncertain():
    assert not yahoo_split_basis([], {}, Instrument("fixture", "ABC.DE", "XETR", "EUR", "EUR"),
                                 fetched_at=datetime(2026,1,6,tzinfo=timezone.utc), requested_end="2026-01-07")


def test_berlin_wrong_season_and_daily_schedule():
    summer = datetime(2026, 7, 1, 13, 45, tzinfo=timezone.utc)
    assert decision("45 13 * * 1-5", "US", summer)["wait_seconds"] == 300
    assert decision("45 14 * * 1-5", "US", summer)["enabled"] is False
    assert decision("0 12 * * *", "US", summer)["scheduled"] is False
