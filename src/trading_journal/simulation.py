"""Daily OHLC execution model. It returns evidence and never mutates trades."""
from datetime import date

from .market import calendar, eligible_session, normalized_price
from .models import Trigger, number, r_multiple
from .storage import digest, encode


def simulate(proposal, history, version="daily-v2"):
    result = {"proposal_id": proposal["proposal_id"], "calculation_version": version,
              "input_hash": digest(encode([proposal, history])), "status": "pending",
              "ambiguity": False, "assumptions": [], "provider": history.get("provider")}
    if proposal.get("status") == "cancelled":
        return dict(result, status="cancelled")
    if proposal.get("trigger_type") not in set(Trigger):
        return dict(result, status="unsimulatable", reason="non_mechanical_trigger")
    if history.get("adjustment") != "split" or not history.get("adjustment_evidence"):
        return dict(result, status="unavailable", reason="uncertain_split_basis")
    if not proposal.get("quote_unit") or not history.get("quote_unit"):
        return dict(result, status="unavailable", reason="unknown_quote_unit")
    units = ["GBP" if unit == "GBp" else unit for unit in (proposal["quote_unit"], history["quote_unit"])]
    if units[0] != units[1]:
        return dict(result, status="unavailable", reason="incompatible_quote_currencies")
    result["price_unit"] = units[0]
    cal = calendar(proposal["calendar"])
    created = proposal.get("created_at") or proposal["date"]
    first = eligible_session(created, proposal["calendar"])
    if len(created) == 10:
        result["assumptions"].append("date_only_creation_uses_next_session")
    expiry = date.fromisoformat(proposal["trigger_expiry"])
    sign = 1 if proposal["direction"] == "long" else -1
    # The caller must supply a documented factor for the proposal's price basis.
    if not history.get("proposal_factor"):
        return dict(result, status="unavailable", reason="missing_proposal_split_factor")
    factor = number(history["proposal_factor"], positive=True)
    entry, stop, target, boundary = [normalized_price(proposal[k], proposal["quote_unit"]) * factor
                                    for k in ("entry_price", "stop_price", "target_price", "entry_boundary")]
    bars = {b["session"]: b for b in history["bars"] if b.get("completed") is True}
    if not bars:
        return result
    end = max(bars)
    position = None
    confirmation = False
    held = 0
    event_exit = None
    if proposal.get("exit_before_catalyst") == "yes" and proposal.get("catalyst_date"):
        event = proposal["catalyst_date"]
        event_session = cal.date_to_session(event, direction="previous")
        event_exit = (cal.previous_session(event_session) if cal.is_session(event) else event_session).date().isoformat()
    for session in cal.sessions_in_range(first, end):
        day = session.date().isoformat()
        if position is None and (session.date() > expiry or (event_exit and day > event_exit)):
            return dict(result, status="expired")
        if day not in bars:
            return dict(result, status="missing_data", reason="missing_exact_session", session=day)
        bar = bars[day]
        o, h, low, c = [normalized_price(bar[k], history["quote_unit"]) for k in ("open", "high", "low", "close")]
        if low > min(o, c) or h < max(o, c) or low > h:
            raise ValueError(f"Invalid completed OHLC bar for {day}")
        entered = False
        if position is None:
            fill = None
            trigger = proposal["trigger_type"]
            if confirmation:
                fill = o
            elif trigger == "stop":
                if sign * (o-entry) >= 0:
                    fill = o
                elif (h >= entry if sign == 1 else low <= entry):
                    fill = entry
            elif trigger == "limit":
                if sign * (o-entry) <= 0:
                    fill = o
                elif (low <= entry if sign == 1 else h >= entry):
                    fill = entry
            elif trigger == "close_confirmed":
                confirmation = sign * (c-entry) >= 0
                continue
            confirmation = False
            if fill is None or sign * (fill-boundary) > 0:
                continue
            if sign * (fill-stop) <= 0:
                return dict(result, status="unavailable", reason="fill_does_not_establish_positive_risk")
            position = fill
            entered = True
            result.update(entry_session=day, fill_price=str(fill), initial_stop=str(stop))
        held += 1
        stop_touched = low <= stop if sign == 1 else h >= stop
        target_touched = h >= target if sign == 1 else low <= target
        exit_price = None
        status = None
        if not entered and sign * (o-stop) <= 0:
            exit_price, status = o, "stopped"
        elif not entered and sign * (o-target) >= 0:
            exit_price, status = target, "target"
        elif stop_touched:
            exit_price, status = stop, "stopped"
            result["ambiguity"] = target_touched or entered
        elif target_touched:
            exit_price, status = target, "target"
            result["ambiguity"] = entered
        elif event_exit and day == event_exit:
            exit_price, status = c, "catalyst_exit"
        elif held >= int(proposal["max_holding_days"]):
            exit_price, status = c, "timeout"
        if exit_price is not None:
            return dict(result, status=status, exit_session=day, exit_price=str(exit_price),
                        realized_r=str(r_multiple(proposal["direction"], position, stop, exit_price)), holding_sessions=held)
    return dict(result, status="open" if position is not None else "pending")
