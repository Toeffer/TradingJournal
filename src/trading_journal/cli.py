"""Public JSON-capable command line interface."""
import argparse
import json
from pathlib import Path
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tj", description="Trading journal reliability tools")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--json", action="store_true", help="Return structured JSON")
    commands = parser.add_subparsers(dest="group", required=True)
    commands.add_parser("validate")
    migration = commands.add_parser("migrate")
    migration.add_argument("--dry-run", action="store_true")
    report = commands.add_parser("report")
    report.add_argument("kind", choices=["journal", "proposal", "scanner", "recommendation", "weekly", "health", "all"], default="all", nargs="?")
    report.add_argument("--dry-run", action="store_true")
    for group, actions in {"trade": ["open", "close", "correct", "stop"],
                           "proposal": ["add", "cancel", "link"],
                           "outcomes": ["update", "recalculate"],
                           "research": ["prepare", "finalize"]}.items():
        sub = commands.add_parser(group).add_subparsers(dest="action", required=True)
        for action in actions:
            command = sub.add_parser(action)
            command.add_argument("--input", required=True, help="JSON file or - for stdin")
            command.add_argument("--idempotency-key", required=True)
            command.add_argument("--dry-run", action="store_true")
    # Accept output selection in every command position without ambiguous subparser defaults.
    raw = list(sys.argv[1:] if argv is None else argv)
    json_output = "--json" in raw
    raw = [arg for arg in raw if arg != "--json"]
    args = parser.parse_args(raw)
    from jsonschema.exceptions import ValidationError
    try:
        if args.group == "validate":
            from .validation import validate
            result = validate(args.root)
            status = 1 if result["errors"] else 0
        elif args.group == "report":
            from .reports import report
            result = report(args.root, args.kind, dry_run=args.dry_run)
            status = 0
        elif args.group == "migrate":
            from .migration import migrate
            result = migrate(args.root, dry_run=args.dry_run)
            status = 0
        else:
            from .journal import mutate
            payload = json.loads(sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Input must be a JSON object")
            if args.group in {"trade", "proposal"}:
                result = mutate(args.root, args.group, args.action, payload,
                                key=args.idempotency_key, dry_run=args.dry_run)
            elif args.group == "outcomes":
                from .outcomes import update
                result = update(args.root, payload, recalculate=args.action == "recalculate", dry_run=args.dry_run, key=args.idempotency_key)
            else:
                from .research import prepare, finalize
                result = (prepare if args.action == "prepare" else finalize)(args.root, payload, dry_run=args.dry_run, key=args.idempotency_key)
            status = 0
        if json_output:
            print(json.dumps(result, ensure_ascii=False, allow_nan=False))
        elif args.group == "validate":
            print(f"{len(result['errors'])} errors; {len(result['warnings'])} warnings")
            for issue in result["errors"] + result["warnings"]:
                print(f"{issue['kind']}: {issue['record']}: {issue['message']}")
        else:
            prefix = "Preview" if args.dry_run else "Saved"
            if "record" in result:
                row = result["record"]
                record_id = row['trade_id'] if args.group == 'trade' else row['proposal_id']
                print(f"{prefix} {record_id}: {row['status']}; entry {row['entry_price']}; stop {row.get('current_stop', row.get('stop_price'))}; R {row.get('r_multiple') or row.get('planned_r') or 'unknown'}")
                for issue in result["issues"]:
                    print(f"{issue['kind']}: {issue['message']}")
            elif "results" in result:
                print(f"{prefix}: {len(result['results'])} outcome results; {len(result['differences'])} comparisons")
            elif "dataset" in result:
                print(f"{prefix}: {result['dataset']} ({result['candidate_count']} candidates)")
            elif "run_id" in result:
                print(f"{prefix}: research run {result['run_id']}")
            elif "closed_trades" in result:
                print(f"{prefix} reports: {result['closed_trades']} closed trades; {result['trades_with_r']} with R; {result['validation_errors']} validation errors")
            else:
                print(f"{prefix}: {result}")
        return status
    except (ValueError, OSError, KeyError, TypeError, ValidationError) as exc:
        print(json.dumps({"error": str(exc)}) if json_output else f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
