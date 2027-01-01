"""Deterministic reporting from structured facts, including missing-data coverage."""
from collections import Counter, defaultdict
from decimal import Decimal
from datetime import datetime
from zoneinfo import ZoneInfo
import tomllib

from .models import number
from .risk import breakers
from .storage import Store, encode


def report(root, kind="all", *, dry_run=False):
    with Store(root) as store:
        _, trades = store.read_csv("trades.csv")
        _, proposals = store.read_csv("data/proposals.csv")
        _, recommendations = store.read_csv("data/recommendations.csv")
        outcomes = store.read_json("data/outcomes.json", [])
        latest = {}
        for result in outcomes:
            identity = (result.get("observation_id", result.get("proposal_id")), result.get("horizon"), result["calculation_version"])
            latest[identity] = result
        outcomes = list(latest.values())
        observations = store.read_json("data/observations.json", [])
        by_id = {o["observation_id"]: o for o in observations}
        rules = tomllib.loads(store.path("config/risk.toml").read_text(encoding="utf-8"))
        rule_versions = {p.stem: tomllib.loads(p.read_text(encoding="utf-8"))["learning_phase"]
                         for p in store.path("data/rule_versions").glob("*.toml")}
        closed = [t for t in trades if t["status"] == "closed"]
        known = [number(t["r_multiple"]) for t in closed if t.get("r_multiple")]
        summary = {"closed_trades": len(closed), "trades_with_r": len(known),
                   "mean_r": str(sum(known, Decimal(0))/len(known)) if known else None,
                   "proposals": len(proposals), "recommendations": len(recommendations),
                   "outcome_coverage": dict(Counter(o.get("eligibility", o.get("status")) for o in outcomes)),
                   "breakers": breakers(trades, rules["learning_phase"], rule_versions)}
        groups = defaultdict(list)
        for result in outcomes:
            obs = by_id.get(result.get("observation_id"), {})
            key = tuple(str(obs.get(k, "unknown")) for k in ("market", "provider", "score_version", "selection_method", "setup_type")) + (result["calculation_version"], str(result.get("horizon", "proposal")))
            groups[key].append(result)
        summary["cohorts"] = [{"dimensions": list(key), "n": len(rows),
                               "complete": sum(r.get("eligibility") == "complete" for r in rows),
                               "mean_price_return_pct": str(sum((number(r["return_pct"]) for r in rows if r.get("eligibility") == "complete"), Decimal(0)) / sum(r.get("eligibility") == "complete" for r in rows)) if any(r.get("eligibility") == "complete" for r in rows) else None}
                              for key, rows in sorted(groups.items())]
        summary["paid_data_decision"] = {"status": "deferred",
            "closed_trade_gate": len(known) >= 30,
            "resolved_proposal_gate": len({o["proposal_id"] for o in outcomes if o.get("status") in {"stopped", "target", "timeout", "catalyst_exit"}}) >= 20,
            "scanner_evaluation": "not_verified", "four_week_completeness": "not_verified",
            "limitations": dict(Counter(o.get("reason") for o in outcomes if o.get("eligibility") in {"unavailable", "missing_data"}))}
        from .models import validate_record
        new_records = [r for r in trades if r.get("schema_version") == "2"]
        summary["new_record_missing_facts"] = sum(i.kind == "missing_fact" for row in new_records for i in validate_record(row))
        from .validation import validate
        validation = validate(root)
        summary["validation_errors"] = len(validation["errors"])
        summary["validation_warnings"] = len(validation["warnings"])
        bundle_status = Counter()
        for path in store.path("data/bundles").glob("*.json"):
            bundle_status[store.read_json(str(path.relative_to(store.root)))["status"]] += 1
        summary["published_runs"] = dict(bundle_status)
        summary["publication_failures"] = "See Actions diagnostics; failed bundles do not write canonical data"
        evaluation = store.read_json("research/scanner-evaluation.json", {})
        summary["paid_data_decision"]["scanner_evaluation"] = evaluation.get("status", "not_verified")
        current_year, current_week, _ = datetime.now(ZoneInfo("Europe/Berlin")).isocalendar()
        current_name = f"weekly-{current_year}-{current_week:02d}.json"
        prior_weeks = [store.read_json(str(p.relative_to(store.root))) for p in sorted(store.path("research/reports").glob("weekly-*.json")) if p.name < current_name][-4:]
        summary["paid_data_decision"]["four_week_completeness"] = len(prior_weeks) == 4 and all(w.get("validation_errors") == 0 and w.get("new_record_missing_facts") == 0 for w in prior_weeks)
        decisions, reasons = Counter(), Counter()
        for path in store.path("research/manifests").glob("research-*.json"):
            for candidate in store.read_json(str(path.relative_to(store.root)))["candidates"]:
                decisions[candidate["decision"]] += 1
                reasons.update(candidate["rejection_reasons"])
        summary["research_funnel"] = {"decisions": dict(decisions), "rejection_reasons": dict(reasons)}
        lines = ["# Journal measurement", "", f"Closed trades: {len(closed)}; computable R: {len(known)}; missing R: {len(closed)-len(known)}.",
                 f"Mean recorded R: {summary['mean_r'] or 'unavailable'}. Broker P&L is never inferred from capital deployed.", "",
                 f"Circuit-breaker assessment: {summary['breakers']['status']}.", "",
                 "## Outcome coverage", "", "| Status | Records |", "|---|---:|"]
        lines.extend(f"| {status} | {count} |" for status,count in sorted(summary["outcome_coverage"].items()))
        lines += ["", "Returns measure split-adjusted prices only; dividends, fees and FX are excluded.", "",
                  "## Research funnel", "", "| Decision | Count |", "|---|---:|"]
        lines.extend(f"| {decision} | {count} |" for decision,count in sorted(decisions.items()))
        lines += ["", "## Data decision", "", "Paid data and IBKR integration remain deferred. Read the paired JSON for evidence-gate status and observed limitations.", ""]
        report_text = "\n".join(lines)
        changes = {f"research/reports/{kind}.json": encode(summary), f"research/reports/{kind}.md": report_text.encode()}
        if kind in {"all", "journal"}:
            changes["research/journal-stats.md"] = report_text.encode()
        if kind in {"all", "scanner"}:
            table = ["# Scanner price-return evaluation", "", "| Market / provider / score / selection / setup / calculation / horizon | N | Complete | Mean price return % |", "|---|---:|---:|---:|"]
            table.extend(f"| {' / '.join(c['dimensions'])} | {c['n']} | {c['complete']} | {c['mean_price_return_pct'] or 'unavailable'} |" for c in summary["cohorts"])
            table += ["", "Legacy peak-selected observations are not part of the first scheduled observation cohort.", ""]
            changes["research/scanner-summary.md"] = "\n".join(table).encode()
        if kind in {"all", "proposal"}:
            controls = Counter(p.get("traded", "unknown") or "unknown" for p in proposals)
            proposal_text = "# Proposal measurement\n\n| Actually traded | Ideas |\n|---|---:|\n" + "\n".join(f"| {group} | {n} |" for group,n in sorted(controls.items()))
            proposal_text += "\n\nSimulation results are in the versioned outcome store. A simulated fill is never a real trade.\n"
            changes["research/proposal-stats.md"] = proposal_text.encode()
            cards = ["# Proposal review cards", "", "Only explicitly qualified recommendations appear here. Logging and execution require their own commands.", ""]
            for row in recommendations:
                if row.get("action_for_week") == "enter_if_triggered":
                    cards.append(f"- {row['ticker']}: trigger {row.get('entry_trigger')}; stop {row.get('stop_price')}; target {row.get('target_price')}; expires {row.get('trigger_expiry')}.")
            changes["research/proposal-drafts.md"] = ("\n".join(cards)+"\n").encode()
        if kind in {"all", "recommendation"} and store.path("scripts/summarize_recommendations.py").exists():
            import sys
            from .legacy import module
            sys.path.insert(0, str(store.root / "scripts"))
            renderer = module(store.root, "summarize_recommendations")
            changes["research/recommendation-book.md"] = renderer.render_rows(recommendations).encode()
        if kind in {"all", "weekly"}:
            year, week, _ = datetime.now(ZoneInfo("Europe/Berlin")).isocalendar()
            changes[f"research/reports/weekly-{year}-{week:02d}.json"] = encode(summary)
            changes[f"research/reports/weekly-{year}-{week:02d}.md"] = report_text.encode()
            changes[f"research/digest-v2-{year}-{week:02d}.md"] = report_text.encode()
        store.commit(changes, dry_run=dry_run)
        return summary
