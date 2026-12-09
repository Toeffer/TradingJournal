from datetime import datetime, timezone
import importlib
from pathlib import Path
import sys

from trading_journal import collector
from trading_journal.market import Instrument, calendar


class FixtureClock(datetime):
    @classmethod
    def now(cls, tz=None):
        value = cls(2026, 1, 2, 15, 0, 10, tzinfo=timezone.utc)
        return value.astimezone(tz) if tz else value.replace(tzinfo=None)


class FixtureProvider:
    def metadata(self, ticker):
        eu = ticker.endswith(".DE")
        return Instrument("fixture:"+ticker, ticker, "XETR" if eu else "XNYS", "EUR" if eu else "USD", "EUR" if eu else "USD")

    def quote(self, instrument):
        return dict(price="10.5", observed_at="2026-01-02T15:00:00Z", fetched_at="2026-01-02T15:00:10Z", quote_unit=instrument.quote_unit, raw={"fixture": True})

    def history(self, instrument, start, end):
        bars = [dict(session=s.date().isoformat(), open="10", high="10.1", low="9.9", close="10", raw_close="10", volume="1000000", completed=True)
                for s in calendar(instrument.calendar).sessions_in_range("2025-08-01", "2026-01-02")]
        bars[-1].update(close="10.5", high="10.6", volume="500000", completed=False)
        return dict(instrument_id=instrument.instrument_id, provider="fixture", fetched_at="2026-01-02T15:00:10Z", quote_unit=instrument.quote_unit,
                    adjustment="split", adjustment_evidence="explicit fixture pairs", bars=bars)


def acquired_bundles(monkeypatch, source):
    monkeypatch.setattr(collector, "datetime", FixtureClock)
    monkeypatch.setattr(collector, "Alpaca", FixtureProvider)
    monkeypatch.setattr(collector, "Yahoo", FixtureProvider)
    sys.path.insert(0, str(source / "scanner"))
    us = importlib.import_module("run_scan")
    snapshot = {"latestTrade": {"p": 10.5, "t": "2026-01-02T15:00:00Z"},
                "dailyBar": {"o": 10, "h": 10.6, "l": 9.9, "c": 10.5, "v": 500000},
                "prevDailyBar": {"c": 10}}
    monkeypatch.setattr(us, "fetch_snapshots", lambda tickers, config: {t: snapshot for t in tickers})
    return (collector.collect(source, "US", "fixture-us", scheduled=True, tickers=["ABC"]),
            collector.collect(source, "EU", "fixture-eu", scheduled=True, tickers=["ABC.DE"]))


def test_both_collectors_keep_units_and_inputs_without_writing_trades(monkeypatch):
    source = Path(__file__).parents[1]
    original = (source / "trades.csv").read_bytes()
    us, eu = acquired_bundles(monkeypatch, source)
    for bundle in (us, eu):
        assert bundle["status"] == "success", bundle.get("failures")
        assert bundle["coverage"] == {"requested": 1, "received": 1}
        assert len(bundle["observations"]) == 1
        assert bundle["observations"][0]["selection_method"] == "scheduled"
        assert bundle["observations"][0]["input_hash"] in bundle["inputs"]
    assert eu["observations"][0]["average_traded_value_currency"] == "EUR"
    assert eu["observations"][0]["average_traded_value_usd"] is None
    assert (source / "trades.csv").read_bytes() == original
