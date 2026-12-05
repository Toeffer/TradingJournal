"""Explicitly confirmed trade mutations; research has no access to this path."""
from dataclasses import asdict
from datetime import datetime, timezone
import tomllib

from .models import Issue, identifier, number, r_multiple, validate_record
from .storage import Store, csv_bytes, digest, encode


def mutate(root, group, action, payload, *, key, dry_run=False):
    if not key or len(key) > 200:
        raise ValueError("Mutations require an idempotency key of 1–200 characters")
    with Store(root) as store:
        requests = store.read_json("data/idempotency.json", {})
        request_hash = digest(encode([group, action, payload]))
        if key in requests:
            if requests[key]["input_hash"] != request_hash:
                raise ValueError("Idempotency key was already used with different input")
            return requests[key]["result"]
        proposal = group == "proposal"
        path = "data/proposals.csv" if proposal else "trades.csv"
        fields, rows = store.read_csv(path)
        id_field = "proposal_id" if proposal else "trade_id"
        rules = tomllib.loads(store.path("config/risk.toml").read_text(encoding="utf-8"))
        now = datetime.now(timezone.utc).isoformat()
        before = None
        creating = action in {"open", "add"}
        if creating:
            row = {k: str(v) if v is not None else "" for k, v in payload.items()
                   if k not in {"confirmed", "unknown_fields", "unknown_reason"}}
            if not proposal and payload.get("confirmed") is not True:
                raise ValueError("A real trade requires confirmed=true")
            if not proposal:
                identifier(row.get("instrument_id"))
                identifier(row.get("exchange"))
            if not row.get(id_field):
                year = now[:4]
                used = [int(r[id_field].split("-")[-1]) for r in rows
                        if r.get(id_field, "").startswith(year + "-") and r[id_field].split("-")[-1].isdigit()]
                row[id_field] = f"{year}-{max(used, default=0)+1:04d}"
            if any(r[id_field] == row[id_field] for r in rows):
                raise ValueError("Record identifier already exists")
            row.update(schema_version="2", rule_version=digest(store.path("config/risk.toml").read_bytes()))
            row["status"] = "pending" if proposal else "open"
            if proposal:
                row.setdefault("created_at", now)
                row.setdefault("date", row["created_at"][:10])
                row.setdefault("max_holding_days", str(rules["horizons"]["default_proposal_holding_days"]))
                row.setdefault("exit_before_catalyst", "yes" if row.get("catalyst_date") else "no")
                row.setdefault("traded", "no")
            else:
                row["initial_stop"] = row.get("stop_price", "")
                row["current_stop"] = row.get("stop_price", "")
                row["initial_stop_provenance"] = "explicit_at_recording" if row.get("stop_price") else "unknown"
                row["unknown_fields"] = ";".join(payload.get("unknown_fields", []))
                row["unknown_reason"] = payload.get("unknown_reason", "")
            rows.append(row)
        else:
            matches = [r for r in rows if r.get(id_field) == payload.get(id_field)]
            if len(matches) != 1:
                raise ValueError("Supply one existing record identifier")
            row = matches[0]
            before = dict(row)
            if action == "close":
                if row["status"] != "open" or payload.get("confirmed") is not True:
                    raise ValueError("Closing requires an open trade and confirmed=true")
                for field in ("exit_price", "date_closed"):
                    if not payload.get(field) and (field not in payload.get("unknown_fields", []) or not payload.get("unknown_reason")):
                        raise ValueError(f"Closure requires {field} or an explicit unknown with a reason")
                row.update({k: str(payload[k]) if payload[k] is not None else "" for k in ("exit_price", "date_closed", "closed_at", "pnl", "followed_plan", "lesson") if k in payload})
                row["status"] = "closed"
                for field in ("closed_at", "pnl", "followed_plan", "lesson"):
                    if not row.get(field) and (field not in payload.get("unknown_fields", []) or not payload.get("unknown_reason")):
                        raise ValueError(f"Explicitly acknowledge unknown {field} and supply unknown_reason")
                if payload.get("unknown_fields"):
                    row["unknown_fields"] = ";".join(sorted(set(row.get("unknown_fields", "").split(";")) | set(payload["unknown_fields"]))).strip(";")
                    row["unknown_reason"] = (row.get("unknown_reason", "") + "; closure: " + payload["unknown_reason"]).lstrip("; ")
            elif action in {"correct", "stop"}:
                if not payload.get("reason"):
                    raise ValueError("Corrections and stop updates require a reason")
                if action == "stop":
                    if row["status"] != "open":
                        raise ValueError("Stops can only change on open positions")
                    row.setdefault("initial_stop", row.get("stop_price", ""))
                    row.setdefault("initial_stop_provenance", "legacy_recorded_unverified")
                    row["current_stop"] = str(number(payload.get("current_stop"), positive=True))
                else:
                    changes = payload.get("changes", {})
                    if not changes or set(changes) & {id_field, "status", "schema_version", "rule_version"}:
                        raise ValueError("Correction must name editable facts; IDs and state are immutable")
                    row.update({k: str(v) if v is not None else "" for k, v in changes.items()})
                    if "stop_price" in changes:
                        row["initial_stop"] = row["stop_price"]
                        row["initial_stop_provenance"] = "corrected_with_reason"
            elif action == "cancel" and proposal:
                if row["status"] != "pending":
                    raise ValueError("Only pending proposals may be cancelled")
                row["status"] = "cancelled"
            elif action == "link" and proposal:
                _, trades = store.read_csv("trades.csv")
                linked = [t for t in trades if t["trade_id"] == payload.get("trade_id")]
                if len(linked) != 1 or linked[0]["ticker"] != row["ticker"] or linked[0]["direction"] != row["direction"]:
                    raise ValueError("Linked trade must exist and match ticker and direction")
                row.update(trade_id=payload["trade_id"], traded="yes")
            else:
                raise ValueError("Unsupported state transition")
        issues = validate_record(row, proposal=proposal,
                                 minimum_r=str(rules["learning_phase"]["proposal_min_planned_r"]),
                                 legacy=row.get("schema_version") != "2")
        for field, ledger, identity in (("trade_id", "trades.csv", "trade_id"), ("recommendation_id", "data/recommendations.csv", "recommendation_id")):
            if row.get(field) and (proposal or field != "trade_id"):
                linked = [r for r in store.read_csv(ledger)[1] if r.get(identity) == row[field]]
                if len(linked) != 1 or linked[0].get("ticker") != row["ticker"]:
                    raise ValueError(f"Invalid {field} link")
        errors = [i.message for i in issues if i.kind == "error"]
        if errors:
            raise ValueError("; ".join(errors))
        if action == "stop" and before:
            old_stop = before.get("current_stop") or before.get("initial_stop") or before.get("stop_price")
            if old_stop:
                sign = 1 if row["direction"] == "long" else -1
                if sign * (number(row["current_stop"]) - number(old_stop)) < 0:
                    issues.append(Issue("risk", row[id_field], "Stop moved farther from the initial risk boundary"))
        if creating and not proposal:
            unknown = set(payload.get("unknown_fields", []))
            missing = [i.message.removeprefix("Unknown ") for i in issues if i.kind == "missing_fact"]
            missing += [f for f in ("instrument_id", "exchange", "quote_unit", "catalyst") if not row.get(f)]
            if any(f not in unknown for f in missing) or (missing and not payload.get("unknown_reason")):
                raise ValueError("List missing facts in unknown_fields and provide unknown_reason: " + ", ".join(missing))
        stop = row.get("initial_stop") or row.get("stop_price")
        for price, output in (("target_price", "planned_r"), ("exit_price", "r_multiple")):
            if row.get(price) and stop:
                try:
                    row[output] = str(r_multiple(row["direction"], row["entry_price"], stop, row[price]))
                except ValueError:
                    row[output] = ""
        if not proposal and number(row["position_size"]) > number(rules["learning_phase"]["max_position_size_eur"]):
            issues.append(Issue("risk", row[id_field], "Position exceeds configured cap"))
        if not proposal and row["status"] == "open":
            opened = [t for t in rows if t["status"] == "open"]
            policy = rules["learning_phase"]
            if len(opened) > policy["max_open_positions"]:
                issues.append(Issue("risk", row[id_field], "Open-position limit exceeded"))
            if sum(number(t["position_size"]) for t in opened) > number(policy["max_total_position_value_eur"]):
                issues.append(Issue("risk", row[id_field], "Total deployed-capital limit exceeded"))
            if row.get("sector") and sum(t.get("sector") == row["sector"] for t in opened) > policy["max_per_sector"]:
                issues.append(Issue("risk", row[id_field], "Sector concentration limit exceeded"))
            if row.get("event_hold_intent") == "yes" and number(row["position_size"]) > number(policy["binary_event_max_position_size_eur"]):
                issues.append(Issue("risk", row[id_field], "Event-hold position exceeds half-size cap"))
            from .risk import breakers
            versions = {p.stem: tomllib.loads(p.read_text(encoding="utf-8"))["learning_phase"]
                        for p in store.path("data/rule_versions").glob("*.toml")}
            assessment = breakers(rows, policy, versions)
            if assessment["status"] != "clear":
                issues.append(Issue("risk", row[id_field], "Chronological breaker assessment: " + assessment["status"]))
        for record in rows:
            for field in record:
                if field not in fields:
                    fields.append(field)
        changes = {path: csv_bytes(rows, fields)}
        rule_content = store.path("config/risk.toml").read_bytes()
        changes[f"data/rule_versions/{digest(rule_content)}.toml"] = rule_content
        if action == "link":
            trade_fields, trades = store.read_csv("trades.csv")
            trade = next(t for t in trades if t["trade_id"] == row["trade_id"])
            if trade.get("candidate_ref") not in {None, "", row[id_field]}:
                raise ValueError("Trade already has another candidate reference; correct it explicitly")
            trade["candidate_ref"] = row[id_field]
            if "candidate_ref" not in trade_fields:
                trade_fields.append("candidate_ref")
            changes["trades.csv"] = csv_bytes(trades, trade_fields)
        result = {"record": row, "issues": [asdict(i) for i in issues]}
        history = store.read_json("data/audit_history.json", [])
        history.append({"timestamp": now, "key": key, "operation": f"{group}.{action}",
                        "reason": payload.get("reason", ""), "before": before, "after": dict(row)})
        requests[key] = {"input_hash": request_hash, "result": result}
        changes.update({"data/audit_history.json": encode(history), "data/idempotency.json": encode(requests)})
        store.commit(changes, dry_run=dry_run)
        return result
