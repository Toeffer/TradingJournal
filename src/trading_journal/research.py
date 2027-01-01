"""Freeze discovery independently of scanner rankings, validate before publication."""
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import subprocess
import tomllib

from jsonschema import Draft202012Validator, FormatChecker

from .models import filename_id, identifier, number, validate_record
from .providers import Alpaca, Yahoo
from .storage import Store, csv_bytes, digest, encode, request

# Existing RESEARCH_BRIEF limits, versioned in every frozen dataset.
QUALIFICATION_RULES = {"version": "research-brief-v1", "market_cap_min_usd": "500000000",
                       "market_cap_max_usd": "10000000000", "min_average_traded_value_usd": "25000000"}


def qualify(candidate, frozen):
    """Qualification uses frozen facts; analysis cannot supply replacement prices."""
    for field in ("market_cap_usd", "average_traded_value_usd"):
        if frozen.get(field) is None:
            raise ValueError(f"{candidate['ticker']}: unavailable frozen {field}")
        number(frozen[field], positive=True)
    cap = number(frozen["market_cap_usd"])
    if not number(QUALIFICATION_RULES["market_cap_min_usd"]) <= cap <= number(QUALIFICATION_RULES["market_cap_max_usd"]):
        raise ValueError("Market capitalization fails the existing research bounds")
    if number(frozen["average_traded_value_usd"]) < number(QUALIFICATION_RULES["min_average_traded_value_usd"]):
        raise ValueError("Liquidity fails the existing research minimum")
    if not frozen.get("history", {}).get("bars"):
        raise ValueError("Qualified research requires frozen price history")
    if not any(e.get("source_type") == "market" for e in candidate["evidence"]):
        raise ValueError("Qualified research requires structured market evidence")
    for gate in ("tradeability", "expectations", "risk"):
        check = candidate.get("checks", {}).get(gate, {})
        if check.get("status") != "pass" or not check.get("reason"):
            raise ValueError(f"Qualified research requires an evidenced {gate} check")
        if not check.get("evidence_urls") or not set(check["evidence_urls"]) <= {e["url"] for e in candidate["evidence"]}:
            raise ValueError(f"{gate} check must reference recorded evidence")

SCHEMA = {"type": "object", "required": ["schema_version", "dataset_hash", "candidates"],
          "properties": {"schema_version": {"const": 2}, "dataset_hash": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
                         "candidates": {"type": "array", "items": {"type": "object", "required": ["ticker", "decision", "setup_category", "evidence", "rejection_reasons"],
                         "properties": {"ticker": {"type": "string"}, "decision": {"enum": ["ACTIONABLE", "EARLY_WATCH", "REJECT"]},
                                        "setup_category": {"enum": ["upcoming_event", "completed_event", "price_structure"]},
                                        "evidence": {"type": "array"}, "rejection_reasons": {"type": "array", "items": {"enum": ["unavailable_data", "failed_evidence", "liquidity", "setup", "risk"]}}}}}}}
SCHEMA["properties"]["candidates"]["items"]["properties"]["evidence"]["items"] = {
    "type": "object", "required": ["url", "source_type", "verified_at"],
    "properties": {"url": {"type": "string", "format": "uri"},
                   "source_type": {"enum": ["primary", "market", "secondary"]},
                   "verified_at": {"type": ["string", "null"], "format": "date-time"}}}


def prepare(root, payload, *, dry_run=False, key=None):
    now = datetime.now(timezone.utc)
    with Store(root) as store:
        key = key or digest(encode(payload))
        _, _, prior = request(store, key, "research.prepare", payload)
        if prior is not None:
            return prior
        _, recommendations = store.read_csv("data/recommendations.csv")
        _, trades = store.read_csv("trades.csv")
        candidates = {c["ticker"]: dict(c) for c in payload["candidates"]}
        if len(candidates) != len(payload["candidates"]):
            raise ValueError("Discovery pool contains duplicate tickers")
        for row in recommendations + [t for t in trades if t["status"] == "open"]:
            if row.get("status") not in {"archived", "invalidated", "expired"}:
                candidates.setdefault(row["ticker"], {"ticker": row["ticker"]})
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
        dataset = {"schema_version": 2, "prepared_at": now.isoformat(), "repository_revision": revision,
                   "rule_hash": digest(store.path("config/risk.toml").read_bytes()),
                   "rule_config": store.path("config/risk.toml").read_text(encoding="utf-8"),
                   "qualification_rules": QUALIFICATION_RULES,
                   "recommendation_history": store.read_csv("data/recommendation_reviews.csv")[1],
                   "open_positions": [t for t in trades if t["status"] == "open"],
                   "method_hashes": {str(p.relative_to(store.root)).replace("\\", "/"): digest(p.read_bytes())
                                     for p in sorted(store.path("research_method").glob("*.md"))}, "candidates": []}
    # Network acquisition happens outside the local writer lock.
    for ticker, candidate in sorted(candidates.items()):
        identifier(ticker)
        item = {"ticker": ticker, "discovery": candidate, "market_cap": None, "missing": ["market_cap"]}
        if ticker in payload.get("fixtures", {}):
            item.update(payload["fixtures"][ticker])
        else:
            try:
                provider = Yahoo() if ticker.endswith((".DE", ".L")) else Alpaca()
                instrument = provider.metadata(ticker)
                item.update(instrument=asdict(instrument), quote=provider.quote(instrument),
                            history=provider.history(instrument, (now-timedelta(days=150)).date().isoformat(), (now+timedelta(days=1)).date().isoformat()))
                from .market import normalized_price
                from .models import number
                bars = [b for b in item["history"]["bars"] if b.get("completed")][-20:]
                if bars:
                    item["average_traded_value"] = str(sum(normalized_price(b["close"], instrument.quote_unit) * number(b["volume"]) for b in bars) / len(bars))
                    item["average_traded_value_currency"] = instrument.currency
                    item["average_traded_value_usd"] = item["average_traded_value"] if instrument.currency == "USD" else None
            except (ValueError, OSError, KeyError, IndexError) as exc:
                item["missing"].append("provider_data")
                item["provider_error"] = str(exc)
        dataset["candidates"].append(item)
    content = encode(dataset)
    with Store(root) as store:
        requests, request_hash, prior = request(store, key, "research.prepare", payload)
        if prior is not None:
            return prior
        name = f"research/datasets/{digest(content)}.json"
        result = {"dataset": name, "dataset_hash": digest(content), "candidate_count": len(candidates)}
        requests[key] = {"input_hash": request_hash, "result": result}
        changes = {name: content, "data/idempotency.json": encode(requests)}
        for candidate in dataset["candidates"]:
            if candidate.get("history"):
                cache = encode(candidate)
                changes[f"data/research_cache/{digest(cache)}.json"] = cache
        store.commit(changes, dry_run=dry_run)
    return result


def finalize(root, payload, *, dry_run=False, key=None):
    Draft202012Validator(SCHEMA, format_checker=FormatChecker()).validate(payload)
    with Store(root) as store:
        key = key or digest(encode(payload))
        requests, request_hash, prior = request(store, key, "research.finalize", payload)
        if prior is not None:
            return prior
        content = store.path(f"research/datasets/{payload['dataset_hash']}.json").read_bytes()
        if digest(content) != payload["dataset_hash"]:
            raise ValueError("Frozen dataset checksum mismatch")
        import json
        dataset = json.loads(content)
        if dataset["rule_hash"] != digest(store.path("config/risk.toml").read_bytes()):
            raise ValueError("Rules changed after research preparation")
        if dataset.get("qualification_rules") != QUALIFICATION_RULES:
            raise ValueError("Research qualification rules changed; prepare again")
        if dataset["recommendation_history"] != store.read_csv("data/recommendation_reviews.csv")[1]:
            raise ValueError("Recommendation history changed; prepare a new shared dataset")
        if dataset.get("open_positions", []) != [t for t in store.read_csv("trades.csv")[1] if t["status"] == "open"]:
            raise ValueError("Open positions changed; prepare a new shared dataset")
        frozen = {c["ticker"] for c in dataset["candidates"]}
        supplied = [c["ticker"] for c in payload["candidates"]]
        if set(supplied) != frozen or len(supplied) != len(set(supplied)):
            raise ValueError("Finalize must cover every frozen candidate exactly once")
        rules = tomllib.loads(store.path("config/risk.toml").read_text(encoding="utf-8"))
        as_of = datetime.fromisoformat(dataset["prepared_at"]).date()
        for candidate in payload["candidates"]:
            if candidate["decision"] == "REJECT":
                if not candidate["rejection_reasons"]:
                    raise ValueError("Rejection needs structured reasons")
                continue
            qualify(candidate, next(c for c in dataset["candidates"] if c["ticker"] == candidate["ticker"]))
            if candidate.get("setup_type") == "post-earnings-drift" and candidate["setup_category"] != "completed_event":
                raise ValueError("Post-earnings setups require completed-event classification")
            if not candidate["evidence"] or not all(e.get("url", "").startswith("https://") and e.get("verified_at") for e in candidate["evidence"]):
                raise ValueError("Qualified research requires timestamped evidence")
            if candidate["setup_category"] in {"upcoming_event", "completed_event"}:
                if not any(e.get("source_type") == "primary" and e.get("verified_at") for e in candidate["evidence"]):
                    raise ValueError("Event setups require a verified primary source")
                event = datetime.fromisoformat(candidate["catalyst_date"]).date()
                days = (event-as_of).days
                if candidate["setup_category"] == "upcoming_event":
                    valid = 0 <= days <= rules["horizons"]["actionable_catalyst_days"] if candidate["decision"] == "ACTIONABLE" else 21 < days <= rules["horizons"]["discovery_catalyst_days"]
                    if not valid:
                        raise ValueError("Event is outside the configured research horizon")
                elif days > 0 or not candidate.get("completed_event_evidence") or not candidate.get("formation_at"):
                    raise ValueError("Post-event setup requires completed-event and formation evidence")
            if candidate["decision"] == "ACTIONABLE":
                if candidate.get("trigger_expiry", "") < as_of.isoformat():
                    raise ValueError("Actionable setup has expired")
                if candidate["setup_category"] == "completed_event":
                    formed = datetime.fromisoformat(candidate["formation_at"].replace("Z", "+00:00"))
                    if formed.date() < event or formed.date() > as_of:
                        raise ValueError("Formation must follow completed event and precede analysis")
                proposal = dict(candidate, schema_version="2", proposal_id="research-validation", status="pending")
                errors = [i.message for i in validate_record(proposal, proposal=True,
                          minimum_r=str(rules["learning_phase"]["proposal_min_planned_r"])) if i.kind == "error"]
                if errors:
                    raise ValueError("; ".join(errors))
        manifest = encode(payload)
        run_id = filename_id(payload.get("run_id", digest(manifest)))
        report_path = f"research/research-{run_id}.md"
        if store.path(f"research/manifests/research-{run_id}.json").exists() and store.path(f"research/manifests/research-{run_id}.json").read_bytes() != manifest:
            raise ValueError("Research run IDs are immutable")
        changes = {}
        updates = payload.get("recommendation_changes", [])
        reviews = payload.get("reviews", [])
        if bool(updates) != bool(reviews):
            raise ValueError("Recommendation changes require matching review records")
        if updates:
            from .legacy import module
            legacy = module(store.root, "validate_recommendations")
            registry_fields, registry = store.read_csv("data/recommendations.csv")
            review_fields, previous_reviews = store.read_csv("data/recommendation_reviews.csv")
            existing_ids = {r["review_id"] for r in previous_reviews}
            if any(r["review_id"] in existing_ids for r in reviews):
                raise ValueError("Review history is append-only; review ID already exists")
            by_id = {r["recommendation_id"]: r for r in registry}
            for row in updates:
                if row.get("source_report") != report_path:
                    raise ValueError(f"Recommendation source_report must be {report_path}")
                if row["ticker"] not in frozen:
                    raise ValueError("Recommendation was not included in frozen research")
                decision = next(c["decision"] for c in payload["candidates"] if c["ticker"] == row["ticker"])
                if row.get("action_for_week") == "enter_if_triggered" and decision != "ACTIONABLE":
                    raise ValueError("Only an Actionable candidate can produce an entry recommendation")
                by_id[row["recommendation_id"]] = row
            registry = list(by_id.values())
            issues = []
            checked = legacy.validate_registry(registry, issues, rules["learning_phase"]["proposal_min_planned_r"])
            legacy.validate_reviews(previous_reviews + reviews, checked, issues, rules["learning_phase"]["proposal_min_planned_r"])
            if any(i.level == "error" for i in issues):
                raise ValueError("; ".join(i.message for i in issues if i.level == "error"))
            for row in updates:
                matches = [r for r in reviews if r["recommendation_id"] == row["recommendation_id"]]
                if not matches:
                    raise ValueError("Every updated recommendation requires a review")
                latest = max(matches, key=lambda r: r["reviewed_at"])
                for field in set(review_fields) & set(registry_fields) - {"notes"}:
                    if field in latest and latest[field] != row.get(field, ""):
                        raise ValueError(f"Latest review disagrees with registry: {field}")
                for field, ledger, identity in (("linked_trade_id", "trades.csv", "trade_id"),
                                               ("linked_proposal_id", "data/proposals.csv", "proposal_id")):
                    if row.get(field):
                        linked = [r for r in store.read_csv(ledger)[1] if r[identity] == row[field]]
                        if len(linked) != 1 or linked[0]["ticker"] != row["ticker"]:
                            raise ValueError("Recommendation link is missing or mismatched")
                        if field == "linked_trade_id" and row.get("action_for_week") == "manage" and linked[0].get("status") != "open":
                            raise ValueError("A manage recommendation must refer to an open trade")
            archive = csv_bytes(reviews, review_fields)
            archive_path = f"research/decisions/decisions-{as_of.isoformat()}-{digest(archive)}"
            changes.update({"data/recommendations.csv": csv_bytes(registry, registry_fields),
                            "data/recommendation_reviews.csv": csv_bytes(previous_reviews + reviews, review_fields),
                            archive_path + ".csv": archive,
                            archive_path + ".meta.json": encode({"sha256": digest(archive), "row_count": len(reviews)})})
            import sys
            sys.path.insert(0, str(store.root / "scripts"))
            renderer = module(store.root, "summarize_recommendations")
            changes["research/recommendation-book.md"] = renderer.render_rows(registry).encode("utf-8")
        report = "# Candidate research\n\nDataset: " + payload["dataset_hash"] + "\n\n"
        for candidate in payload["candidates"]:
            report += f"## {candidate['ticker']} — {candidate['decision']}\n\n"
            for field in ("setup_category", "thesis", "direction", "entry_price", "stop_price", "target_price",
                          "trigger_type", "trigger_expiry", "entry_boundary", "catalyst_date", "formation_at"):
                if candidate.get(field) is not None:
                    report += f"- {field}: {candidate[field]}\n"
            if candidate["rejection_reasons"]:
                report += "- Rejection reasons: " + ", ".join(candidate["rejection_reasons"]) + "\n"
            for gate, check in sorted(candidate.get("checks", {}).items()):
                report += f"- {gate}: {check.get('status')} — {check.get('reason')}\n"
            report += "\n"
            for evidence in candidate["evidence"]:
                report += f"- [{evidence['source_type']}]({evidence['url']}), verified {evidence['verified_at']}\n"
            report += "\n"
        result = {"run_id": run_id, "dataset_hash": payload["dataset_hash"]}
        requests[key] = {"input_hash": request_hash, "result": result}
        changes.update({f"research/manifests/research-{run_id}.json": manifest,
                      f"research/research-{run_id}.md": report.encode(),
                      "data/idempotency.json": encode(requests)})
        store.commit(changes, dry_run=dry_run)
        return result
