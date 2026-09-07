"""Derive current research and alert views from immutable observations."""
from datetime import datetime, timedelta, timezone

from .legacy import module
from .market import normalized_price
from .models import timestamp
from .storage import Store, csv_bytes, digest, encode


def snapshot(root, *, dry_run=False, archive=False):
    with Store(root) as store:
        observations = store.read_json("data/observations.json", [])
        current = {}
        cutoff = datetime.now(timezone.utc)-timedelta(days=7)
        for row in sorted(observations, key=lambda r: (timestamp(r["observed_at"]), r["observation_id"])):
            if row.get("selection_method") == "legacy_peak_selected" or timestamp(row["observed_at"]) < cutoff:
                continue
            current[row["instrument_id"]] = row
        builder = module(store.root, "build_research_snapshot")
        if not current:
            return {"coverage": 0, "status": "unavailable"}
        rows = builder.build_rows(list(current.values()), "unknown")
        source = {r["ticker"]: r for r in current.values()}
        for row in rows:
            original = source[row["ticker"]]
            row["price"] = str(normalized_price(original["price"], original["quote_unit"]))
            row["currency"] = original["currency"]
            row["avg_dollar_volume"] = original.get("average_traded_value_usd") or ""
            row["average_traded_value"] = original.get("average_traded_value") or ""
            row["average_traded_value_currency"] = original["currency"]
            row["quote_unit"] = original["quote_unit"]
            row["observation_id"] = original["observation_id"]
        fields = builder.FIELDS + ["average_traded_value", "average_traded_value_currency", "quote_unit", "observation_id"]
        content = csv_bytes(rows, fields)
        changes = {"data/research_snapshot.csv": content,
                   "data/research_snapshot.meta.json": encode({"schema_version": 2, "sha256": digest(content),
                       "row_count": len(rows), "markets": sorted({r["market"] for r in rows}),
                       "observations": [r["observation_id"] for r in rows]})}
        if archive:
            changes[f"research/snapshots/research_snapshot-{digest(content)}.csv"] = content
        store.commit(changes, dry_run=dry_run)
        return {"coverage": len(rows), "sha256": digest(content), "status": "success"}
