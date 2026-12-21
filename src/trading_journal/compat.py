"""Compatibility entry points for acquisition; legacy mode is explicit at cutover."""
import argparse
import json
from pathlib import Path
from uuid import uuid4

from .collector import collect
from .models import filename_id
from .storage import Store, encode, immutable


def collect_main(root, market, legacy_main, argv=None):
    parser = argparse.ArgumentParser(description="Acquire a versioned market-data bundle")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--run-id", default=str(uuid4()))
    parser.add_argument("--scheduled", action="store_true")
    parser.add_argument("--legacy", action="store_true", help="Temporary pre-cutover workflow compatibility")
    args = parser.parse_args(argv)
    if args.legacy:
        with Store(root):
            return legacy_main()
    run_id = filename_id(args.run_id)
    bundle = collect(root, market, run_id, scheduled=args.scheduled)
    target = args.output or Path(root) / ".tj/acquisition" / (run_id + ".json")
    immutable(target, encode(bundle))
    print(json.dumps({"status": bundle["status"], "coverage": bundle["coverage"], "bundle": str(target)}))
    return 1 if bundle["status"] == "failure" else 0
