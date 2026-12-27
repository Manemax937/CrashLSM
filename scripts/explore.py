"""Crash a seeded random workload at every point and report what recovery got wrong.

    python scripts/explore.py --seed 3 --writes 12 --model posix-weak
    python scripts/explore.py --seed 3 --bug M1             # see a failure report
    python scripts/explore.py --seed 3 --bug M4 --value-size 300
    python scripts/explore.py --seed 3 --nested             # also crash during recovery

Exit status is 0 if no violation was found, 1 otherwise.
"""

import argparse

from crashlsm.engine.bugs import KNOWN, planted
from crashlsm.explore.explorer import explore
from crashlsm.explore.nested import explore_nested
from crashlsm.explore.report import format_report
from crashlsm.explore.workload import generate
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
    parser.add_argument("--show-workload", action="store_true")
    args = parser.parse_args()

    workload = generate(args.seed, args.writes, args.keys, args.value_size)
    if args.show_workload:
        for number, write in enumerate(workload, start=1):
            what = "delete" if write.value is None else f"put {write.value[:6].decode()}..."
            sync = "  (sync)" if write.sync else ""
            print(f"  op {number:<3} {what:<14} key {write.key.decode()}{sync}")
    with planted(*args.bug):
        model = MODELS[args.model]
        if args.nested:
            report = explore_nested(
                workload, model, limit=args.limit, seed=args.seed, value_size=args.value_size
            )
        else:
            report = explore(workload, model, limit=args.limit, seed=args.seed)
    if args.bug:
        print(f"planted bugs: {', '.join(args.bug)}")
    print(
        format_report(
            report, model=args.model, seed=args.seed, writes=args.writes, limit=args.limit
        )
    )
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
