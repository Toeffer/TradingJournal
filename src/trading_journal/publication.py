"""Immutable acquisition bundles and validated, idempotent branch publication."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from jsonschema import Draft202012Validator

from .models import filename_id, identifier, number, timestamp
from .storage import Store, digest, encode, immutable

SCHEMA = {"type": "object", "required": ["schema_version", "run_id", "status", "coverage", "observations", "inputs"],
          "properties": {"schema_version": {"const": 2}, "run_id": {"type": "string", "pattern": "^[A-Za-z0-9._:-]+$"},
                         "status": {"enum": ["success", "degraded", "failure"]},
                         "coverage": {"type": "object", "required": ["requested", "received"],
                                      "properties": {"requested": {"type": "integer", "minimum": 0}, "received": {"type": "integer", "minimum": 0}}},
                         "observations": {"type": "array"}, "inputs": {"type": "object"}}}


def merge(root, bundle, *, dry_run=False):
    Draft202012Validator(SCHEMA).validate(bundle)
    filename_id(bundle["run_id"])
    if bundle["status"] == "failure":
        raise ValueError("Failed acquisition bundles cannot publish canonical data")
    if bundle["coverage"]["received"] > bundle["coverage"]["requested"]:
        raise ValueError("Invalid coverage counts")
    for observation in bundle["observations"]:
        required = {"observation_id", "instrument_id", "run_id", "ticker", "market", "calendar",
                    "quote_unit", "currency", "provider", "score_version", "input_hash", "session",
                    "observed_at", "fetched_at", "price", "score", "selection_method"}
        if required - observation.keys():
            raise ValueError("Observation is missing provenance fields: " + ", ".join(sorted(required-observation.keys())))
        if observation["input_hash"] not in bundle["inputs"]:
            raise ValueError("Observation reproduction input is missing from bundle")
        if digest(encode(bundle["inputs"][observation["input_hash"]])) != observation["input_hash"]:
            raise ValueError("Observation reproduction input checksum mismatch")
        if observation["run_id"] != bundle["run_id"]:
            raise ValueError("Observation belongs to a different acquisition run")
        for key in ("observation_id", "instrument_id", "run_id"):
            identifier(observation[key])
        number(observation["price"], positive=True)
        number(observation["score"])
        timestamp(observation["observed_at"])
        timestamp(observation["fetched_at"])
        if timestamp(observation["observed_at"]) > timestamp(observation["fetched_at"]):
            raise ValueError("Observation timestamp follows fetch timestamp")
    content = encode(bundle)
    with Store(root) as store:
        name = f"data/bundles/{bundle['run_id']}.json"
        if store.path(name).exists() and store.path(name).read_bytes() != content:
            raise ValueError("Run ID already belongs to a different bundle")
        existing = store.read_json("data/observations.json", [])
        by_id = {row["observation_id"]: row for row in existing}
        for row in bundle["observations"]:
            if row["observation_id"] in by_id and by_id[row["observation_id"]] != row:
                raise ValueError("Observation ID collision")
            by_id[row["observation_id"]] = row
        observations = sorted(by_id.values(), key=lambda o: (timestamp(o["observed_at"]), o["observation_id"]))
        current, primary, alerts = {}, {}, {}
        for row in observations:
            instrument = row["instrument_id"]
            if row.get("selection_method") == "legacy_peak_selected":
                continue
            current[instrument] = row
            key = instrument + ":" + row.get("session", "unknown")
            if row.get("selection_method") == "scheduled":
                primary.setdefault(key, row["observation_id"])
                if number(row["score"]) >= number(row.get("alert_threshold", 70)):
                    alerts.setdefault(key, row["observation_id"])
        changes = {name: content, "data/observations.json": encode(observations),
                   "data/current_observations.json": encode(current),
                   "data/cohorts.json": encode({"first_scheduled": primary, "first_alert_crossing": alerts})}
        for raw in bundle["inputs"].values():
            raw_bytes = encode(raw)
            changes[f"data/provider_inputs/{digest(raw_bytes)}.json"] = raw_bytes
        store.commit(changes, dry_run=dry_run)
        return {"run_id": bundle["run_id"], "observations": len(observations)}


def publish(repository, branch, bundle_path):
    """Every retry rebuilds from current remote HEAD; never rebase CSV changes."""
    bundle = json.loads(Path(bundle_path).read_text(encoding="utf-8"))
    if bundle.get("publish") is False:
        return
    for attempt in range(4):
        with tempfile.TemporaryDirectory(prefix="tj-publish-") as directory:
            subprocess.run(["git", "-c", "core.autocrlf=false", "clone", "--depth", "1", "--branch", branch, repository, directory], check=True)
            merge(directory, bundle)
            from .outcomes import update
            with Store(directory) as store:
                observations = store.read_json("data/observations.json", [])
                proposals = store.read_csv("data/proposals.csv")[1]
                histories = {}
                for path in store.path("data/provider_inputs").glob("*.json"):
                    raw = store.read_json(str(path.relative_to(store.root)))
                    if "history" in raw:
                        history = raw["history"]
                        instrument = history.get("instrument_id")
                        if instrument and (instrument not in histories or timestamp(history["fetched_at"]) > timestamp(histories[instrument]["fetched_at"])):
                            histories[instrument] = history
            items = [{"observation": observation, "history": histories[observation["instrument_id"]], "horizon": horizon}
                     for observation in observations if observation["instrument_id"] in histories
                     for horizon in (1, 3, 5, 10, 21)]
            from .market import calendar
            for proposal in proposals:
                if proposal.get("instrument_id") not in histories or not proposal.get("calendar"):
                    continue
                history = dict(histories[proposal["instrument_id"]])
                created = proposal.get("created_at") or proposal["date"]
                cal = calendar(proposal["calendar"])
                day = timestamp(created).astimezone(cal.tz).date().isoformat() if len(created) > 10 else created
                anchor = cal.date_to_session(day, direction="previous").date().isoformat()
                bar = next((b for b in history["bars"] if b["session"] == anchor), {})
                if bar.get("raw_close"):
                    history["proposal_factor"] = str(number(bar["close"], positive=True) / number(bar["raw_close"], positive=True))
                    history["proposal_factor_session"] = anchor
                items.append({"proposal": proposal, "history": history})
            if items:
                update(directory, {"items": items}, key="publication-outcomes:" + bundle["run_id"])
            from .scanner import snapshot
            snapshot(directory)
            from .reports import report
            from .validation import validate
            report(directory)
            validation = validate(directory)
            if validation["errors"]:
                raise ValueError(f"Publication validation failed: {validation['errors']}")
            for script in ("validate_data.py", "validate_candidate_manifest.py", "validate_recommendations.py"):
                args = ["--all"] if script == "validate_candidate_manifest.py" else []
                subprocess.run([sys.executable, str(Path(directory)/"scripts"/script), *args], cwd=directory, check=True)
            def git(*args, check=True):
                return subprocess.run(["git", *args], cwd=directory, check=check, capture_output=True, text=True)
            git("config", "user.name", "github-actions[bot]")
            git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
            git("add", "data", "research")
            if git("diff", "--cached", "--quiet", check=False).returncode == 0:
                return
            git("commit", "-m", f"Publish acquisition {bundle['run_id']}")
            result = git("push", "origin", f"HEAD:refs/heads/{branch}", check=False)
            if result.returncode == 0:
                return
            if "non-fast-forward" not in result.stderr and "fetch first" not in result.stderr:
                raise RuntimeError("Publication push failed: " + result.stderr)
    raise RuntimeError("Publication exhausted three fresh-checkout retries; bundle retained for replay")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--repository")
    parser.add_argument("--branch")
    args = parser.parse_args()
    if args.repository:
        if not args.branch:
            parser.error("--branch is required for publication")
        publish(args.repository, args.branch, args.bundle)
    else:
        print(merge(args.root, json.loads(args.bundle.read_text(encoding="utf-8"))))


if __name__ == "__main__":
    main()
