from pathlib import Path
import shutil
import subprocess

from trading_journal.journal import mutate
from trading_journal.outcomes import update
from trading_journal.reports import report
from trading_journal.research import finalize, prepare
from trading_journal.storage import Store


def test_discovery_research_proposal_simulation_then_explicit_trade(tmp_path):
    source = Path(__file__).parents[1]
    (tmp_path / "config").mkdir()
    shutil.copyfile(source / "config/risk.toml", tmp_path / "config/risk.toml")
    subprocess.run(["git", "init", str(tmp_path)], check=True, capture_output=True)
    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "--allow-empty", "-m", "Fixture"], cwd=tmp_path, check=True, capture_output=True)
    pool = {"candidates": [{"ticker": "ABC", "discovery_source": "human_discovery"}],
            "fixtures": {"ABC": {"instrument": {"instrument_id": "US:ABC"}, "history": {"bars": []}, "missing": ["market_cap"]}}}
    prepared = prepare(tmp_path, pool, key="prepare")
    assert prepare(tmp_path, pool, key="prepare") == prepared
    finalized = finalize(tmp_path, {"schema_version": 2, "dataset_hash": prepared["dataset_hash"],
                                   "candidates": [{"ticker": "ABC", "decision": "REJECT", "setup_category": "price_structure", "evidence": [], "rejection_reasons": ["unavailable_data"]}]}, key="finalize")
    assert finalized["dataset_hash"] == prepared["dataset_hash"]
    proposal = dict(ticker="ABC", direction="long", entry_price="10", stop_price="8", target_price="14",
                    instrument_id="US:ABC", quote_unit="USD",
                    setup_type="breakout", thesis="User supplied measurable setup", created_at="2026-01-02T22:00:00Z",
                    trigger_type="stop", trigger_expiry="2026-01-09", entry_boundary="11", max_holding_days="1", calendar="XNYS")
    saved = mutate(tmp_path, "proposal", "add", proposal, key="proposal")["record"]
    history = dict(provider="fixture", quote_unit="USD", adjustment="split", adjustment_evidence="explicit fixture", proposal_factor="1",
                   bars=[dict(session="2026-01-05", open="10", high="11", low="9", close="10.5", completed=True)])
    results = update(tmp_path, {"items": [{"proposal": saved, "history": history}], "calculation_version": "fixture-v2"}, key="simulate")
    assert results["results"][0]["status"] == "timeout"
    assert not (tmp_path / "trades.csv").exists()
    trade = dict(confirmed=True, ticker="ABC", direction="long", entry_price="10", stop_price="8", target_price="14", position_size="100",
                 setup_type="breakout", date_opened="2026-01-05", opened_at="2026-01-05T14:30:00Z", event_hold_intent="no",
                 instrument_id="US:ABC", exchange="XNYS", quote_unit="USD", catalyst="Price structure")
    opened = mutate(tmp_path, "trade", "open", trade, key="real-open")["record"]
    mutate(tmp_path, "proposal", "link", dict(proposal_id=saved["proposal_id"], trade_id=opened["trade_id"]), key="link")
    mutate(tmp_path, "trade", "close", dict(trade_id=opened["trade_id"], confirmed=True, date_closed="2026-01-05", closed_at="2026-01-05T21:00:00Z",
                                            exit_price="10.5", pnl="5", followed_plan="yes", lesson="User-confirmed closure"), key="real-close")
    summary = report(tmp_path)
    assert summary["closed_trades"] == 1
    assert summary["mean_r"] == "0.25"
    with Store(tmp_path) as store:
        assert len(store.read_csv("trades.csv")[1]) == 1
