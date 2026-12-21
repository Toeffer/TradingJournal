"""Exchange sessions and immutable, explicitly split-normalized price inputs."""
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal
from functools import lru_cache
from typing import Protocol
from zoneinfo import ZoneInfo

import exchange_calendars

from .models import number, timestamp
from .storage import digest, encode


@dataclass(frozen=True)
class Instrument:
    instrument_id: str
    ticker: str
    calendar: str
    quote_unit: str
    currency: str


class Provider(Protocol):
    def metadata(self, ticker: str) -> Instrument: ...
    def history(self, instrument: Instrument, start: str, end: str) -> dict: ...
    def quote(self, instrument: Instrument) -> dict: ...


@lru_cache(maxsize=16)
def calendar(name):
    if name not in {"XNYS", "XETR", "XLON"}:
        raise ValueError("Unsupported exchange calendar")
    return exchange_calendars.get_calendar(name, start="2000-01-01", end="2035-12-31")


def finalization_at(session, name):
    day = datetime.fromisoformat(str(session)[:10]).date() + timedelta(days=1)
    return datetime.combine(day, time(6), ZoneInfo(str(calendar(name).tz)))


def eligible_session(created_at, name):
    cal = calendar(name)
    if len(created_at) == 10:
        # Date-only legacy records never acquire a fabricated time.
        return cal.date_to_session(created_at, direction="next") if not cal.is_session(created_at) else cal.next_session(created_at)
    created = timestamp(created_at)
    local = created.astimezone(cal.tz).date().isoformat()
    session = cal.date_to_session(local, direction="next")
    return cal.next_session(session) if cal.session_open(session).to_pydatetime() <= created else session


def normalized_price(value, unit):
    return number(value, positive=True) / (Decimal(100) if unit == "GBp" else Decimal(1))


def outcome(observation, history, horizon, version="price-v2", *, now):
    """No ordinal-bar fallback: a missing target session remains missing."""
    if isinstance(horizon, bool) or horizon not in {1, 3, 5, 10, 21}:
        raise ValueError("Unsupported outcome horizon")
    input_hash = digest(encode({"observation": observation, "history": history, "horizon": horizon}))
    result = {"observation_id": observation["observation_id"], "horizon": horizon,
              "calculation_version": version, "input_hash": input_hash,
              "calendar_version": exchange_calendars.__version__,
              "price_basis": "split_adjusted_price_return_ex_dividends_fees_fx",
              "provider": history.get("provider"), "return_pct": None}
    if not observation.get("calendar") or not observation.get("quote_unit"):
        return dict(result, eligibility="unavailable", reason="unknown_legacy_identity_or_quote_basis")
    cal = calendar(observation["calendar"])
    session = observation.get("session")
    if not session or not cal.is_session(session):
        return dict(result, eligibility="unavailable", reason="unknown_observation_session")
    target = cal.session_offset(session, horizon).date().isoformat()
    result["target_session"] = target
    cutoff = finalization_at(target, observation["calendar"])
    if now < cutoff:
        return dict(result, eligibility="pending", reason="not_finalized")
    if timestamp(history["fetched_at"]) < cutoff:
        return dict(result, eligibility="pending", reason="requires_fresh_historical_fetch")
    if timestamp(history["fetched_at"]) > now:
        return dict(result, eligibility="pending", reason="fetch_after_calculation_as_of")
    bars = {b["session"]: b for b in history.get("bars", [])}
    if target not in bars or session not in bars:
        return dict(result, eligibility="missing_data", reason="missing_exact_session")
    if bars[target].get("completed") is False:
        return dict(result, eligibility="pending", reason="unfinished_target_bar")
    units = ["GBP" if unit == "GBp" else unit for unit in (observation["quote_unit"], history["quote_unit"])]
    if units[0] != units[1]:
        return dict(result, eligibility="unavailable", reason="incompatible_quote_currencies")
    if history.get("adjustment") != "split" or not history.get("adjustment_evidence"):
        return dict(result, eligibility="unavailable", reason="uncertain_split_basis")
    anchor = bars[session]
    if not anchor.get("raw_close") or not anchor.get("close"):
        return dict(result, eligibility="unavailable", reason="missing_paired_raw_split_prices")
    factor = number(anchor["close"], positive=True) / number(anchor["raw_close"], positive=True)
    signal = normalized_price(observation["price"], observation["quote_unit"]) * factor
    close = normalized_price(bars[target]["close"], history["quote_unit"])
    result.update(eligibility="complete", signal_factor=str(factor),
                  return_pct=str((close / signal - 1) * 100))
    return result
