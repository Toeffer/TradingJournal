"""Public JSON-capable command line interface."""
import argparse
import json
from pathlib import Path
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tj", description="Trading journal reliability tools")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="group", required=True)
    commands.add_parser("validate")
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
    try:
        if args.group == "validate":
            from .validation import validate
            result = validate(args.root)
            status = 1 if result["errors"] else 0
        elif args.group == "report":
            from .reports import report
            result = report(args.root, args.kind, dry_run=args.dry_run)
            status = 0
        else:
            from .journal import mutate
            payload = json.loads(sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8"))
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
            print(("Preview" if args.dry_run else "Saved") + ": " + str(result))
        return status
    except (ValueError, OSError, KeyError) as exc:
        print(json.dumps({"error": str(exc)}) if json_output else f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
