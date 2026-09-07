"""Chronological breaker evidence; subsequent profits cannot remove breaches."""
from datetime import timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from .models import number, timestamp


def breakers(trades, rules, rule_versions=None):
    events, unknown = [], []
    daily, weekly = {}, {}
    streak = 0
    pause_until = None
    ordered = []
    for trade in trades:
        if trade.get("status") != "closed":
            continue
        if not all(trade.get(f) for f in ("closed_at", "r_multiple", "rule_version")) or trade.get("rule_version") not in (rule_versions or {}):
            unknown.append(trade["trade_id"])
        else:
            ordered.append(trade)
    for trade in sorted(ordered, key=lambda t: (timestamp(t["closed_at"]), t["trade_id"])):
        when = timestamp(trade["closed_at"]).astimezone(ZoneInfo("Europe/Berlin"))
        effective = rule_versions[trade["rule_version"]]
        day = when.date().isoformat()
        week = when.date().isocalendar()[:2]
        value = number(trade["r_multiple"])
        daily[day] = daily.get(day, Decimal(0)) + value
        weekly[week] = weekly.get(week, Decimal(0)) + value
        for kind, total, limit in (("daily", daily[day], effective["daily_loss_limit_r"]),
                                    ("weekly", weekly[week], effective["weekly_loss_limit_r"])):
            if total <= number(limit):
                events.append({"kind": kind, "trade_id": trade["trade_id"], "at": when.isoformat(), "total_r": str(total)})
        streak = streak + 1 if value < 0 else 0
        if streak >= effective["consecutive_loss_count"]:
            pause_until = when + timedelta(days=effective["pause_days_after_consecutive_losses"])
            events.append({"kind": "loss_pause", "trade_id": trade["trade_id"], "at": when.isoformat(), "until": pause_until.isoformat()})
    for event in events:
        event["certainty"] = "unknown" if unknown else "confirmed"
    return {"status": "unknown" if unknown else "breached" if events else "clear",
            "events": events, "unknown_records": unknown,
            "pause_until": pause_until.isoformat() if pause_until else None}
