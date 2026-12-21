"""Append-only calculation records; terminal results are immutable per version."""
from datetime import datetime, timezone

from .market import outcome
from .models import timestamp
from .simulation import simulate
from .storage import Store, digest, encode, request

TERMINAL = {"complete", "stopped", "target", "timeout", "catalyst_exit", "expired", "cancelled"}


def update(root, payload, *, recalculate=False, dry_run=False, key=None):
    version = payload.get("calculation_version", "price-v2")
    if version == "legacy-original":
        raise ValueError("The original legacy calculation version is read-only")
    if recalculate and (not payload.get("reason") or not payload.get("calculation_version")):
        raise ValueError("Recalculation requires a reason and a new calculation_version")
    now = timestamp(payload.get("as_of", datetime.now(timezone.utc).isoformat()))
    with Store(root) as store:
        requests, request_hash, prior_result = request(store, key or digest(encode(payload)), "outcomes.recalculate" if recalculate else "outcomes.update", payload)
        if prior_result is not None:
            return prior_result
        records = store.read_json("data/outcomes.json", [])
        if recalculate and any(r["calculation_version"] == version for r in records):
            raise ValueError("Recalculation requires a previously unused calculation version")
        previous = list(records)
        observations = {r["observation_id"]: r for r in store.read_json("data/observations.json", [])}
        proposals = {r["proposal_id"]: r for r in store.read_csv("data/proposals.csv")[1]}
        results = []
        for item in payload.get("items", []):
            if "proposal" in item:
                source = proposals.get(item["proposal"]["proposal_id"])
                if source is None:
                    raise ValueError("Simulation refers to an unknown proposal")
                for field in ("ticker", "direction", "entry_price", "stop_price", "target_price", "created_at", "entry_boundary"):
                    if str(item["proposal"].get(field, "")) != source.get(field, ""):
                        raise ValueError("Simulation input differs from recorded proposal: " + field)
                result = simulate(item["proposal"], item["history"], version)
                identity = {"proposal_id": result["proposal_id"]}
            else:
                source = observations.get(item["observation"]["observation_id"])
                if source is None:
                    raise ValueError("Outcome refers to an unknown observation")
                for field in ("ticker", "price", "observed_at"):
                    if str(item["observation"].get(field, "")) != str(source.get(field, "")):
                        raise ValueError("Outcome input changes an immutable observation: " + field)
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
            result.setdefault("reason", "scheduled_calculation")
            if payload.get("reason"):
                result["recalculation_reason"] = payload["reason"]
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
