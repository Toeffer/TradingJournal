"""Shared checks across current ledgers without rewriting legacy records."""
from dataclasses import asdict
import tomllib

from .models import Issue, validate_record
from .storage import Store


def validate(root):
    issues = []
    with Store(root) as store:
        rules = tomllib.loads(store.path("config/risk.toml").read_text(encoding="utf-8"))
        ledgers = {}
        for path, id_field in (("trades.csv", "trade_id"), ("data/proposals.csv", "proposal_id"),
                               ("data/recommendations.csv", "recommendation_id")):
            _, rows = store.read_csv(path)
            ledgers[id_field] = {row.get(id_field): row for row in rows}
            if len(ledgers[id_field]) != len(rows):
                issues.append(Issue("error", path, "Duplicate record IDs"))
            if id_field != "recommendation_id":
                for row in rows:
                    issues.extend(validate_record(row, proposal=id_field == "proposal_id",
                                                  legacy=row.get("schema_version") != "2",
                                                  minimum_r=str(rules["learning_phase"]["proposal_min_planned_r"])))
        for group in ledgers.values():
            for key, row in group.items():
                for field, target in (("trade_id", "trade_id"), ("linked_trade_id", "trade_id"),
                                      ("linked_proposal_id", "proposal_id"), ("recommendation_id", "recommendation_id")):
                    if row.get(field) and row[field] not in ledgers[target]:
                        issues.append(Issue("error", key, f"Unknown foreign key {field}: {row[field]}"))
        if store.path("scripts/validate_recommendations.py").exists():
            from .legacy import module
            legacy = module(store.root, "validate_recommendations")
            issues.extend(Issue("error" if i.level == "error" else "missing_fact", i.path, i.message)
                          for i in legacy.run_validation())
        if store.path("scripts/validate_candidate_manifest.py").exists():
            from .legacy import module
            legacy = module(store.root, "validate_candidate_manifest")
            for path in sorted(store.path("research/manifests").glob("candidates-*.json")):
                manifest = store.read_json(str(path.relative_to(store.root)))
                issues.extend(Issue("error", str(path.relative_to(store.root)), error)
                              for error in legacy.validate_manifest(manifest, root=store.root))
        baseline = store.read_json("data/migrations/ee57be9-baseline.json", {})
        from .storage import digest
        for path, facts in baseline.get("files", {}).items():
            if path.startswith(("research/snapshots/", "research/decisions/", "research/manifests/")):
                if not store.path(path).exists() or digest(store.path(path).read_bytes()) != facts["sha256"]:
                    issues.append(Issue("error", path, "Original archive bytes changed"))
        for path in store.path("data/provider_inputs").glob("*.json"):
            if digest(path.read_bytes()) != path.stem:
                issues.append(Issue("error", str(path), "Provider input checksum mismatch"))
        for directory in ("data/outcome_inputs", "research/datasets"):
            for path in store.path(directory).glob("*.json"):
                if digest(path.read_bytes()) != path.stem:
                    issues.append(Issue("error", str(path), "Frozen input checksum mismatch"))
        observations = store.read_json("data/observations.json", [])
        observation_ids = {o.get("observation_id") for o in observations}
        if len(observation_ids) != len(observations):
            issues.append(Issue("error", "data/observations.json", "Duplicate observation IDs"))
        for result in store.read_json("data/outcomes.json", []):
            if result.get("observation_id") and result["observation_id"] not in observation_ids:
                issues.append(Issue("error", "data/outcomes.json", "Outcome refers to unknown observation"))
            if result.get("proposal_id") and result["proposal_id"] not in ledgers["proposal_id"]:
                issues.append(Issue("error", "data/outcomes.json", "Outcome refers to unknown proposal"))
            if result.get("source_input_hash") and not store.path(f"data/outcome_inputs/{result['source_input_hash']}.json").exists():
                issues.append(Issue("error", "data/outcomes.json", "Outcome reproduction input is missing"))
        from jsonschema import Draft202012Validator, FormatChecker
        from .research import SCHEMA
        for path in store.path("research/manifests").glob("research-*.json"):
            manifest = store.read_json(str(path.relative_to(store.root)))
            issues.extend(Issue("error", str(path), error.message) for error in Draft202012Validator(SCHEMA, format_checker=FormatChecker()).iter_errors(manifest))
            if not store.path(f"research/datasets/{manifest.get('dataset_hash')}.json").exists():
                issues.append(Issue("error", str(path), "Research dataset is missing"))
    return {"errors": [asdict(i) for i in issues if i.kind == "error"],
            "warnings": [asdict(i) for i in issues if i.kind != "error"]}
