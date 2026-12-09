import pytest

from trading_journal.models import number, validate_record
from trading_journal.storage import Store, digest, encode


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", "banana", "0", "-1"])
def test_invalid_positive_numbers(value):
    with pytest.raises(ValueError):
        number(value, positive=True)


def test_recovery_replays_all_ledgers(tmp_path):
    with Store(tmp_path) as store:
        transaction = [{"path": name, "content": content.hex(), "sha256": digest(content)}
                       for name, content in {"a.csv": b"first", "b.csv": b"second"}.items()]
        (store.control / "transaction.json").write_bytes(encode(transaction))
        (tmp_path / "a.csv").write_bytes(b"first")
    with Store(tmp_path):
        assert (tmp_path / "b.csv").read_bytes() == b"second"
    assert not (tmp_path / ".tj/transaction.json").exists()


def test_recovery_rejects_corruption_before_writing(tmp_path):
    with Store(tmp_path) as store:
        (store.control / "transaction.json").write_bytes(encode([
            {"path": "a", "content": b"ok".hex(), "sha256": digest(b"ok")},
            {"path": "b", "content": b"bad".hex(), "sha256": "wrong"}]))
    with pytest.raises(ValueError):
        with Store(tmp_path):
            pass
    assert not (tmp_path / "a").exists()


def test_audit_malformed_trade_rejected():
    assert any(i.kind == "error" for i in validate_record({"trade_id": "2026-9999", "direction": "long", "status": "open", "position_size": "-100"}))


def test_third_same_minute_archive_keeps_first_two(tmp_path, monkeypatch):
    from datetime import datetime, timezone
    from scripts import build_research_snapshot as builder
    monkeypatch.setattr(builder, "ARCHIVE_DIR", tmp_path)
    when = datetime(2026, 1, 1, 9, 30, tzinfo=timezone.utc)
    paths = [builder.archive_snapshot(content, now=when) for content in [b"one", b"two", b"three"]]
    assert len(set(paths)) == 3
    assert [p.read_bytes() for p in paths] == [b"one", b"two", b"three"]
