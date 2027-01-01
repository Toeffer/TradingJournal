"""Add deterministic legacy observations without rewriting any original ledger."""
from .storage import Store, digest, encode


def migrate(root, *, dry_run=False):
    with Store(root) as store:
        _, signals = store.read_csv("data/scanner_signals.csv")
        observations = store.read_json("data/observations.json", [])
        outcomes = store.read_json("data/outcomes.json", [])
        known = {o["observation_id"] for o in observations}
        for index, row in enumerate(signals):
            identity = "legacy-" + digest(encode([index, row]))
            if identity in known:
                continue
            observation = dict(row, observation_id=identity, schema_version=2,
                               run_id="legacy-import-ee57be9", instrument_id="legacy:" + row["ticker"],
                               provider=row.get("source", "unknown"), observed_at=row["timestamp"],
                               fetched_at=None, quote_unit=None, score_version="legacy-unverified",
                               selection_method="legacy_peak_selected", input_hash=digest(encode(row)),
                               session=None, calendar=None)
            observations.append(observation)
            for horizon, field in ((1, "one_day_return"), (3, "three_day_return"), (5, "five_day_return"),
                                   (10, "ten_day_return"), (21, "twenty_one_day_return")):
                if row.get(field):
                    outcomes.append({"observation_id": identity, "horizon": horizon,
                                     "calculation_version": "legacy-original", "input_hash": digest(encode(row)),
                                     "return_pct": row[field], "eligibility": "legacy_unverified",
                                     "price_basis": "unknown", "provider": row.get("source", "unknown")})
        store.commit({"data/observations.json": encode(observations), "data/outcomes.json": encode(outcomes)}, dry_run=dry_run)
        return {"observations": len(observations), "outcomes": len(outcomes)}
