import subprocess

import pytest

from trading_journal.publication import publish
from trading_journal.storage import encode
from test_publication import bundle


def test_retry_exhaustion_retains_bundle_and_uses_fresh_checkouts(tmp_path, monkeypatch):
    path = tmp_path / "bundle.json"
    original = encode(bundle("retry", "2026-01-02T15:00:00Z"))
    path.write_bytes(original)
    clones, pushes = [], []
    monkeypatch.setattr("trading_journal.reports.report", lambda *args, **kwargs: {})
    monkeypatch.setattr("trading_journal.validation.validate", lambda *args: {"errors": []})
    monkeypatch.setattr("trading_journal.scanner.snapshot", lambda *args: {})
    monkeypatch.setattr("trading_journal.outcomes.update", lambda *args, **kwargs: {})

    def run(command, **kwargs):
        if "clone" in command:
            clones.append(command[-1])
        if command[:2] == ["git", "push"]:
            pushes.append(kwargs["cwd"])
            return subprocess.CompletedProcess(command, 1, "", "non-fast-forward")
        return subprocess.CompletedProcess(command, 1 if command[:2] == ["git", "diff"] else 0, "", "")

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(RuntimeError, match="exhausted"):
        publish("fixture-repository", "fixture", path)
    assert len(pushes) == 4
    assert len(set(clones)) == 4
    assert path.read_bytes() == original
