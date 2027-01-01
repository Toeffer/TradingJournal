from copy import deepcopy

import pytest
from jsonschema import ValidationError

from trading_journal.publication import merge
from trading_journal.storage import Store, digest, encode


def bundle(run, observed, market="US"):
    raw = {"history": {"instrument_id": market + ":ABC", "provider": "fixture", "quote_unit": "USD",
                       "fetched_at": observed, "adjustment": "split", "adjustment_evidence": "fixture", "bars": []}}
    input_hash = digest(encode(raw))
    return {"schema_version": 2, "run_id": run, "status": "success", "coverage": {"requested": 1, "received": 1},
            "observations": [{"observation_id": run, "run_id": run, "instrument_id": market + ":ABC",
                              "observed_at": observed, "fetched_at": observed, "price": "10", "score": "75",
                              "ticker": "ABC", "market": market, "calendar": "XNYS", "quote_unit": "USD", "currency": "USD",
                              "provider": "fixture", "score_version": "fixture", "input_hash": input_hash,
                              "session": "2026-01-02", "selection_method": "scheduled"}], "inputs": {input_hash: raw}}


def test_duplicate_and_delayed_bundles_preserve_observations(tmp_path):
    newer = bundle("new", "2026-01-02T17:00:00Z")
    older = bundle("old", "2026-01-02T15:00:00Z")
    merge(tmp_path, newer)
    merge(tmp_path, older)
    merge(tmp_path, newer)
    merge(tmp_path, bundle("eu", "2026-01-02T16:00:00Z", "EU"))
    with Store(tmp_path) as store:
        assert len(store.read_json("data/observations.json")) == 3
        assert store.read_json("data/current_observations.json")["US:ABC"]["observation_id"] == "new"
        assert store.read_json("data/cohorts.json")["first_scheduled"]["US:ABC:2026-01-02"] == "old"


def test_failed_and_incompatible_bundles_never_publish(tmp_path):
    data = bundle("bad", "2026-01-02T15:00:00Z")
    data["status"] = "failure"
    with pytest.raises(ValueError):
        merge(tmp_path, data)
    data["schema_version"] = 999
    with pytest.raises(ValidationError):
        merge(tmp_path, data)
    assert not (tmp_path / "data/observations.json").exists()


def test_conflicting_run_id_is_rejected(tmp_path):
    first = bundle("one", "2026-01-02T15:00:00Z")
    merge(tmp_path, first)
    altered = deepcopy(first)
    altered["observations"][0]["price"] = "12"
    with pytest.raises(ValueError, match="different bundle"):
        merge(tmp_path, altered)
