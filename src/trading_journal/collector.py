"""Acquire immutable bundles without writing any journal ledger."""
import argparse
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import importlib
from pathlib import Path
import sys
import subprocess
import os
import time
import tomllib
from uuid import uuid4

from .market import calendar, normalized_price
from .models import timestamp
from .providers import Alpaca, Yahoo
from .storage import digest, encode, immutable


def collect(root, market, run_id, *, scheduled=False, tickers=None):
    root = Path(root).resolve()
    config_bytes = (root / "scanner/config.toml").read_bytes()
    config = tomllib.loads(config_bytes.decode())
    score_version = "score-v2:" + digest(encode({"config": digest(config_bytes),
        "us": digest((root / "scanner/run_scan.py").read_bytes()),
        "eu": digest((root / "scanner/run_scan_eu.py").read_bytes()),
        "collector": digest(Path(__file__).read_bytes())}))
    sys.path.insert(0, str(root / "scanner"))
    us = importlib.import_module("run_scan")
    eu = importlib.import_module("run_scan_eu")
    universe = root / (config["universe"]["file"] if market == "US" else config["eu"]["universe_file"])
    tickers = tickers or us.read_ticker_list(universe)
    now = datetime.now(timezone.utc)
    observations, inputs, failures = [], {}, []
    snapshots = {}
    snapshot_fetched_at = None
    if market == "US":
        try:
            snapshots = us.fetch_snapshots(tickers, config)
            snapshot_fetched_at = datetime.now(timezone.utc).isoformat()
        except Exception as exc:
            return {"schema_version": 2, "run_id": run_id, "status": "failure",
                    "coverage": {"requested": len(tickers), "received": 0},
                    "observations": [], "inputs": {}, "failures": [{"reason": str(exc)}]}
    received = 0
    for ticker in sorted(tickers):
        try:
            provider = Alpaca() if market == "US" else Yahoo()
            instrument = provider.metadata(ticker)
            if market == "US":
                latest = snapshots[ticker]["latestTrade"]
                quote = {"price": str(latest["p"]), "observed_at": latest["t"],
                         "fetched_at": snapshot_fetched_at, "quote_unit": "USD", "raw": snapshots[ticker]}
            else:
                quote = provider.quote(instrument)
            history = provider.history(instrument, (now-timedelta(days=150)).date().isoformat(), (now+timedelta(days=1)).date().isoformat())
            raw = {"instrument": asdict(instrument), "quote": quote, "history": history,
                   "snapshot": snapshots.get(ticker), "config": config}
            raw_hash = digest(encode(raw))
            inputs[raw_hash] = raw
            received += 1
            cal = calendar(instrument.calendar)
            observed = timestamp(quote["observed_at"])
            session = observed.astimezone(cal.tz).date().isoformat()
            if not cal.is_session(session):
                failures.append({"ticker": ticker, "reason": "quote_has_no_market_session"})
                continue
            fresh = (timestamp(quote["fetched_at"]) - observed).total_seconds() <= 1200
            during_session = cal.session_open(session).to_pydatetime() <= observed <= cal.session_close(session).to_pydatetime()
            selection = "scheduled" if scheduled and fresh and during_session else "manual" if not scheduled else "stale_or_outside_session"
            # Apply exchange-aware elapsed time, retaining existing score weights.
            def fraction(moment, *unused):
                day = moment.astimezone(cal.tz).date().isoformat()
                if not cal.is_session(day):
                    return None
                opened = cal.session_open(day).to_pydatetime()
                closed = cal.session_close(day).to_pydatetime()
                if moment < opened or moment > closed:
                    return None
                return max(0.01, (moment-opened).total_seconds()/(closed-opened).total_seconds())
            bars = [{"t": b["session"], **{k: float(b[v]) for k,v in (("o","open"),("h","high"),("l","low"),("c","close"),("v","volume"))}}
                    for b in history["bars"]]
            if market == "US":
                us.session_elapsed_fraction = fraction
                # Legacy scorer deliberately drops its last bar. Supply current
                # daily snapshot after completed history, even before first bar.
                completed = [b for b in bars if b["t"] < session]
                snapshot = snapshots.get(ticker, {})
                scored = us.score_candidate(ticker, observed.isoformat(), observed, snapshot,
                                            completed + [snapshot.get("dailyBar", {})], {}, config)
            else:
                eu.session_elapsed_fraction_eu = fraction
                if instrument.quote_unit == "GBp":
                    bars = [{**bar, **{k: bar[k]/100 for k in ("o", "h", "l", "c")}} for bar in bars]
                current = next((b for b in bars if b["t"] == session), {})
                quote_row = {"price": float(normalized_price(quote["price"], instrument.quote_unit)), "volume": current.get("v", 0),
                             "open": current.get("o"), "dayHigh": current.get("h"), "dayLow": current.get("l")}
                scored = eu.score_eu_candidate(ticker, observed.isoformat(), observed, quote_row, bars, config, "yahoo")
            if scored is None:
                continue
            row = scored.to_csv_row()
            row["scoring_price"] = row["price"]
            row["scoring_currency"] = instrument.currency
            row["price"] = quote["price"]
            row.update(schema_version=2, observation_id=digest(encode([run_id, instrument.instrument_id, observed.isoformat()])),
                       run_id=run_id, instrument_id=instrument.instrument_id, calendar=instrument.calendar,
                       session=session, observed_at=observed.isoformat(), fetched_at=quote["fetched_at"],
                       provider=history["provider"], quote_unit=instrument.quote_unit, currency=instrument.currency,
                       score_version=score_version, input_hash=raw_hash,
                       selection_method=selection, alert_threshold=config["scanner"].get("min_score_to_alert", 70))
            row["average_traded_value"] = str(normalized_price(quote["price"], instrument.quote_unit) * __import__("decimal").Decimal(str(scored.avg_volume_20d))) if scored.avg_volume_20d else None
            row["average_traded_value_currency"] = instrument.currency
            row["average_traded_value_usd"] = row["average_traded_value"] if instrument.currency == "USD" else None
            observations.append(row)
        except Exception as exc:
            failures.append({"ticker": ticker, "reason": str(exc)})
    return {"schema_version": 2, "run_id": run_id, "status": "failure" if received == 0 else "degraded" if failures else "success",
            "coverage": {"requested": len(tickers), "received": received}, "observations": observations,
            "inputs": inputs, "failures": failures, "config_version": digest(config_bytes),
            "repository_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--market", choices=["US", "EU"], required=True)
    parser.add_argument("--run-id", default=str(uuid4()))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scheduled", action="store_true")
    args = parser.parse_args()
    from .schedule import decision
    timing = decision(os.environ.get("TRIGGER_CRON", ""), args.market, datetime.now(timezone.utc))
    if timing["enabled"]:
        remaining = timing["wait_seconds"]
        while remaining > 0:
            duration = min(60, remaining)
            time.sleep(duration)
            remaining -= duration
        bundle = collect(args.root, args.market, args.run_id, scheduled=args.scheduled or timing["scheduled"])
    else:
        bundle = {"schema_version": 2, "run_id": args.run_id, "status": "success", "publish": False,
                  "coverage": {"requested": 0, "received": 0}, "observations": [], "inputs": {}}
    immutable(args.output, encode(bundle))
    print(bundle["status"], bundle["coverage"])
    return 1 if bundle["status"] == "failure" else 0


if __name__ == "__main__":
    raise SystemExit(main())
