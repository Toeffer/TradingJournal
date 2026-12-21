"""Shared finite Decimal arithmetic and record contracts."""
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from enum import StrEnum
import re


class Direction(StrEnum):
    LONG = "long"
    SHORT = "short"


class Trigger(StrEnum):
    STOP = "stop"
    LIMIT = "limit"
    CLOSE = "close_confirmed"


@dataclass(frozen=True)
class Issue:
    kind: str
    record: str
    message: str


def number(value, *, positive=False):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"Invalid number: {value!r}") from None
    if not result.is_finite() or (positive and result <= 0):
        raise ValueError(f"Invalid {'positive ' if positive else ''}finite number: {value!r}")
    return result


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value):
        raise ValueError(f"Invalid identifier: {value!r}")
    return value


def filename_id(value):
    identifier(value)
    reserved = {"CON", "PRN", "AUX", "NUL"} | {f"{prefix}{i}" for prefix in ("COM", "LPT") for i in range(1,10)}
    if ":" in value or value.split(".")[0].upper() in reserved or value.endswith("."):
        raise ValueError("Run identifier is not a portable filename")
    return value


def timestamp(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None:
        raise ValueError("Timestamp requires an explicit UTC offset")
    return result


def r_multiple(direction, entry, stop, exit_price):
    sign = Decimal(1) if Direction(direction) == Direction.LONG else Decimal(-1)
    entry, stop, exit_price = (number(v, positive=True) for v in (entry, stop, exit_price))
    risk = sign * (entry - stop)
    if risk <= 0:
        raise ValueError("Initial stop must establish positive risk")
    return sign * (exit_price - entry) / risk


def validate_record(row, *, proposal=False, minimum_r="1.5", legacy=False):
    key = row.get("proposal_id" if proposal else "trade_id", "new")
    issues = []
    try:
        identifier(key)
        identifier(row.get("ticker"))
        Direction(row.get("direction"))
        number(row.get("entry_price"), positive=True)
        if not proposal:
            number(row.get("position_size"), positive=True)
        for field in ("stop_price", "initial_stop", "current_stop", "target_price", "exit_price"):
            if row.get(field):
                number(row[field], positive=True)
        for field in ("pnl", "r_multiple", "planned_r"):
            if row.get(field):
                number(row[field])
        for field in ("date", "date_opened", "date_closed", "catalyst_date", "trigger_expiry"):
            if row.get(field):
                date.fromisoformat(row[field])
        for field in ("created_at", "opened_at", "closed_at"):
            if row.get(field):
                timestamp(row[field])
        if row.get("date_closed") and row["date_closed"] < row.get("date_opened", ""):
            raise ValueError("Closure precedes opening")
        if row.get("opened_at") and row.get("closed_at") and timestamp(row["closed_at"]) < timestamp(row["opened_at"]):
            raise ValueError("Closure timestamp precedes opening")
        if not proposal and row.get("status") not in {"open", "closed"}:
            raise ValueError("Invalid trade state")
        if row.get("source") and row["source"] not in {"routine", "scanner", "scanner+routine", "own"}:
            raise ValueError("Invalid source")
        if row.get("followed_plan") and row["followed_plan"] not in {"yes", "no", "partial"}:
            raise ValueError("Invalid followed_plan")
        if row.get("event_hold_intent") and row["event_hold_intent"] not in {"yes", "no", "unknown"}:
            raise ValueError("Invalid event-hold intent")
        if not proposal and row.get("status") == "open" and any(row.get(f) for f in ("date_closed", "exit_price", "pnl")):
            raise ValueError("An open trade cannot contain closure facts")
        if proposal:
            if row.get("status") not in {"pending", "triggered", "stopped", "target", "timeout", "catalyst_exit", "expired", "cancelled"}:
                raise ValueError("Invalid proposal state")
            if row.get("setup_type") not in {"breakout", "pullback", "post-earnings-drift", "special-situation"}:
                raise ValueError("Setup is not configured")
            planned = r_multiple(row["direction"], row["entry_price"], row.get("stop_price"), row.get("target_price"))
            if planned < number(minimum_r):
                raise ValueError("Planned R is below configured minimum")
            holding = number(row.get("max_holding_days"), positive=True)
            if holding != holding.to_integral_value():
                raise ValueError("Holding period must be whole sessions")
            if not row.get("thesis"):
                raise ValueError("Proposal requires a thesis")
            if not legacy:
                identifier(row.get("instrument_id"))
                if row.get("calendar") not in {"XNYS", "XETR", "XLON"} or row.get("quote_unit") not in {"USD", "EUR", "GBP", "GBp"}:
                    raise ValueError("Proposal requires a supported calendar and explicit quote unit")
                Trigger(row.get("trigger_type"))
                timestamp(row.get("created_at", ""))
                date.fromisoformat(row.get("trigger_expiry", ""))
                if row["trigger_expiry"] < row["created_at"][:10]:
                    raise ValueError("Trigger expiry precedes creation")
                boundary = number(row.get("entry_boundary"), positive=True)
                entry = number(row["entry_price"])
                if (row["direction"] == "long" and boundary < entry) or (row["direction"] == "short" and boundary > entry):
                    raise ValueError("Entry boundary excludes trigger price")
        else:
            required_facts = ["date_opened", "stop_price", "setup_type", "opened_at", "event_hold_intent"]
            if row.get("status") == "closed":
                required_facts += ["date_closed", "closed_at", "exit_price", "pnl", "followed_plan", "lesson"]
            for field in required_facts:
                if row.get(field) in {None, "", "unknown"}:
                    issues.append(Issue("missing_fact", key, f"Unknown {field}"))
            if row.get("stop_price"):
                try:
                    r_multiple(row["direction"], row["entry_price"], row["stop_price"], row["entry_price"])
                    if row.get("target_price") and r_multiple(row["direction"], row["entry_price"], row["stop_price"], row["target_price"]) < number(minimum_r):
                        issues.append(Issue("risk", key, "Planned R is below configured minimum"))
                except ValueError as exc:
                    issues.append(Issue("risk", key, str(exc)))
    except (ValueError, TypeError) as exc:
        issues.append(Issue("error", key, str(exc)))
    return issues
