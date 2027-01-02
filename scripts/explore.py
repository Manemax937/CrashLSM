"""Crash a seeded random workload at every point and report what recovery got wrong.

    python scripts/explore.py --seed 3 --writes 12 --model posix-weak
    python scripts/explore.py --seed 3 --bug M1             # see a failure report
    python scripts/explore.py --seed 3 --bug M4 --value-size 300
    python scripts/explore.py --seed 3 --nested             # also crash during recovery

Exit status is 0 if no violation was found, 1 otherwise.
"""

import argparse
import json
from pathlib import Path

from crashlsm.engine.bugs import KNOWN, planted
from crashlsm.explore.explorer import explore
from crashlsm.explore.export import failure_to_json
from crashlsm.explore.nested import explore_nested
from crashlsm.explore.report import format_report
from crashlsm.explore.workload import Compact, Flush, generate
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT

MODELS = {model.name: model for model in (STRICT, POSIX_WEAK, ADVERSARIAL)}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--writes", type=int, default=12)
    parser.add_argument("--keys", type=int, default=4)
    parser.add_argument("--value-size", type=int, default=0, help="pad values to this many bytes")
    parser.add_argument("--model", choices=sorted(MODELS), default="posix-weak")
    parser.add_argument("--limit", type=int, default=4096, help="most images per crash point")
    parser.add_argument("--bug", action="append", default=[], choices=sorted(KNOWN))
    parser.add_argument("--nested", action="store_true", help="also crash during recovery")
    parser.add_argument("--flushes", action="store_true", help="add flush operations")
    parser.add_argument("--compacts", action="store_true", help="add compaction operations")
    parser.add_argument("--json", type=Path, help="write the first failure as JSON")
    parser.add_argument("--show-workload", action="store_true")
    args = parser.parse_args()
    if args.json and args.nested:
        parser.error("--json currently exports direct failures, not nested failures")

    workload = generate(
        args.seed,
        args.writes,
        args.keys,
        args.value_size,
        flushes=args.flushes,
        compacts=args.compacts,
    )
    if args.show_workload:
        for number, op in enumerate(workload, start=1):
            if isinstance(op, Flush):
                print(f"  op {number:<3} flush")
            elif isinstance(op, Compact):
                print(f"  op {number:<3} compact")
            else:
                what = "delete" if op.value is None else f"put {op.value[:6].decode()}..."
                sync = "  (sync)" if op.sync else ""
                print(f"  op {number:<3} {what:<14} key {op.key.decode()}{sync}")
    with planted(*args.bug):
        model = MODELS[args.model]
        if args.nested:
            report = explore_nested(
                workload,
                model,
                limit=args.limit,
                seed=args.seed,
                value_size=args.value_size,
                flushes=args.flushes,
                compacts=args.compacts,
            )
        else:
            report = explore(workload, model, limit=args.limit, seed=args.seed)
        if args.json:
            if not report.failures:
                parser.error("--json requested, but the workload produced no failure to export")
            document = failure_to_json(
                report.failures[0],
                workload,
                model,
                seed=args.seed,
                bug=args.bug[0] if args.bug else None,
            )
    if args.bug:
        print(f"planted bugs: {', '.join(args.bug)}")
    print(
        format_report(
            report, model=args.model, seed=args.seed, writes=args.writes, limit=args.limit
        )
    )
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(f"failure JSON written: {args.json}")
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
