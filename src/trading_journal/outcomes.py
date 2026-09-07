"""Append-only calculation records; terminal results are immutable per version."""
from datetime import datetime, timezone

from .market import outcome
from .simulation import simulate
from .storage import Store, digest, encode, request

TERMINAL = {"complete", "stopped", "target", "timeout", "catalyst_exit", "expired", "cancelled"}


def update(root, payload, *, recalculate=False, dry_run=False, key=None):
    version = payload.get("calculation_version", "price-v2")
    if recalculate and not payload.get("reason"):
        raise ValueError("Recalculation requires a reason and a new calculation_version")
    now = datetime.fromisoformat(payload.get("as_of", datetime.now(timezone.utc).isoformat()).replace("Z", "+00:00"))
    with Store(root) as store:
        requests, request_hash, prior_result = request(store, key or digest(encode(payload)), "outcomes.recalculate" if recalculate else "outcomes.update", payload)
        if prior_result is not None:
            return prior_result
        records = store.read_json("data/outcomes.json", [])
        previous = list(records)
        results = []
        for item in payload.get("items", []):
            if "proposal" in item:
                result = simulate(item["proposal"], item["history"], version)
                identity = {"proposal_id": result["proposal_id"]}
            else:
                result = outcome(item["observation"], item["history"], item["horizon"], version, now=now)
                identity = {"observation_id": result["observation_id"], "horizon": result["horizon"]}
            matches = [r for r in records if all(r.get(k) == v for k, v in identity.items()) and r["calculation_version"] == version]
            terminal = next((r for r in matches if r.get("status", r.get("eligibility")) in TERMINAL), None)
            if terminal:
                if recalculate and terminal["input_hash"] != result["input_hash"]:
                    raise ValueError("Terminal results require a new calculation version")
                results.append(terminal)
                continue
            if result in records:
                results.append(result)
                continue
            result["reason"] = payload.get("reason", result.get("reason", "scheduled_calculation"))
            result["source_input_hash"] = digest(encode(item))
            results.append(result)
            if result not in records:
                records.append(result)
        changes = {"data/outcomes.json": encode(records)}
        for item in payload.get("items", []):
            content = encode(item)
            changes[f"data/outcome_inputs/{digest(content)}.json"] = content
        comparison = [{"old": old, "new": new} for new in results for old in previous
                      if old.get("observation_id", old.get("proposal_id")) == new.get("observation_id", new.get("proposal_id"))
                      and old.get("horizon") == new.get("horizon") and old["calculation_version"] != version]
        if recalculate:
            content = encode({"reason": payload["reason"], "differences": comparison})
            changes[f"research/recalculations/{digest(content)}.json"] = content
        result = {"results": results, "differences": comparison}
        requests[key or digest(encode(payload))] = {"input_hash": request_hash, "result": result}
        changes["data/idempotency.json"] = encode(requests)
        store.commit(changes, dry_run=dry_run)
        return result
