"""Exercise real non-fast-forward rejection and replay on an isolated fixture branch."""
import json
from pathlib import Path
import subprocess

from trading_journal.publication import publish
from trading_journal.storage import encode
from test_publication import bundle


def test_publisher_retries_from_human_commit_and_preserves_both_markets(tmp_path, monkeypatch):
    source = Path(__file__).parents[1]
    original_run = subprocess.run
    remote = tmp_path / "remote.git"
    seed = tmp_path / "seed"

    def git(*args, cwd=None):
        return original_run(["git", *map(str, args)], cwd=cwd, check=True, capture_output=True, text=True)

    git("clone", "--bare", source, remote)
    git("-c", "core.autocrlf=false", "clone", remote, seed)
    git("switch", "-c", "fixture", cwd=seed)
    git("push", "origin", "fixture", cwd=seed)
    us = bundle("fixture-us", "2026-01-02T15:00:00Z")
    eu = bundle("fixture-eu", "2026-01-02T16:00:00Z", "EU")
    us_path, eu_path = tmp_path / "us.json", tmp_path / "eu.json"
    us_path.write_bytes(encode(us))
    eu_path.write_bytes(encode(eu))
    injected = False

    def race(command, *args, **kwargs):
        nonlocal injected
        if command[:2] == ["git", "push"] and not injected:
            injected = True
            (seed / "human-fixture.txt").write_text("Human change must survive publication.\n")
            git("add", "human-fixture.txt", cwd=seed)
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "Human concurrent change", cwd=seed)
            git("push", "origin", "fixture", cwd=seed)
        return original_run(command, *args, **kwargs)

    monkeypatch.setattr(subprocess, "run", race)
    publish(str(remote), "fixture", us_path)
    publish(str(remote), "fixture", eu_path)
    before = git("rev-parse", "refs/heads/fixture", cwd=remote).stdout.strip()
    publish(str(remote), "fixture", eu_path)
    assert git("rev-parse", "refs/heads/fixture", cwd=remote).stdout.strip() == before
    records = json.loads(git("show", "fixture:data/observations.json", cwd=remote).stdout)
    assert {r["observation_id"] for r in records} >= {"fixture-us", "fixture-eu"}
    assert "Human change" in git("show", "fixture:human-fixture.txt", cwd=remote).stdout
    assert injected
