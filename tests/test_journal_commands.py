from pathlib import Path

import pytest

from trading_journal.journal import mutate
from trading_journal.storage import Store


@pytest.fixture
def journal(tmp_path):
    (tmp_path / "config").mkdir()
    (tmp_path / "config/risk.toml").write_bytes((Path(__file__).parents[1] / "config/risk.toml").read_bytes())
    return tmp_path


def trade():
    return dict(confirmed=True, ticker="ABC", direction="long", entry_price="10", stop_price="8", target_price="14",
                position_size="200", date_opened="2026-01-02", opened_at="2026-01-02T15:00:00Z",
                setup_type="breakout", event_hold_intent="no", instrument_id="US:ABC", exchange="XNYS",
                quote_unit="USD", catalyst="price structure")


def test_retry_stop_and_close_preserve_initial_r(journal):
    first = mutate(journal, "trade", "open", trade(), key="open")
    assert any(i["kind"] == "risk" for i in first["issues"])
    assert mutate(journal, "trade", "open", trade(), key="open") == first
    key = first["record"]["trade_id"]
    mutate(journal, "trade", "stop", dict(trade_id=key, current_stop="11", reason="confirmed stop adjustment"), key="stop")
    result = mutate(journal, "trade", "close", dict(trade_id=key, confirmed=True, exit_price="12", date_closed="2026-01-05",
                    closed_at="2026-01-05T15:00:00Z", pnl="40", followed_plan="yes", lesson="recorded by user"), key="close")
    assert result["record"]["r_multiple"] == "1"
    assert result["record"]["initial_stop"] == "8"
    with Store(journal) as store:
        assert len(store.read_csv("trades.csv")[1]) == 1
        assert len(store.read_json("data/audit_history.json")) == 3


def test_unconfirmed_trade_is_never_written(journal):
    data = trade()
    data["confirmed"] = False
    with pytest.raises(ValueError):
        mutate(journal, "trade", "open", data, key="unconfirmed")
    assert not (journal / "trades.csv").exists()


def test_dry_run_and_idempotency_conflict(journal):
    mutate(journal, "trade", "open", trade(), key="one", dry_run=True)
    assert not (journal / "trades.csv").exists()
    mutate(journal, "trade", "open", trade(), key="one")
    data = trade()
    data["entry_price"] = "11"
    with pytest.raises(ValueError, match="different input"):
        mutate(journal, "trade", "open", data, key="one")


def test_later_win_preserves_breaker_event():
    from trading_journal.risk import breakers
    rows = [dict(trade_id=str(i), status="closed", closed_at=f"2026-01-02T{15+i}:00:00Z", r_multiple=value, rule_version="v1")
            for i, value in enumerate(["-1", "-1", "4"])]
    rules = dict(daily_loss_limit_r=-2, weekly_loss_limit_r=-4, consecutive_loss_count=3, pause_days_after_consecutive_losses=3)
    result = breakers(rows, rules, {"v1": rules})
    assert result["status"] == "breached"
    assert any(e["kind"] == "daily" for e in result["events"])
