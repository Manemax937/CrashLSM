import argparse

from crashlsm.explore.fuzz import fuzz
from crashlsm.explore.report import format_report
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT

MODELS = {model.name: model for model in (STRICT, POSIX_WEAK, ADVERSARIAL)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Seeded random crash-workload fuzzing")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--rounds", type=int, default=200)
    parser.add_argument("--writes", type=int, default=12)
    parser.add_argument("--value-size", type=int, default=0)
    parser.add_argument("--model", choices=sorted(MODELS), default="posix-weak")
    parser.add_argument("--bug")
    parser.add_argument("--flushes", action="store_true")
    parser.add_argument("--compacts", action="store_true")
    parser.add_argument("--nested", action="store_true")
    parser.add_argument("--limit", type=int, default=128)
    args = parser.parse_args()

    report = fuzz(
        args.seed,
        args.rounds,
        MODELS[args.model],
        writes=args.writes,
        value_size=args.value_size,
        bug=args.bug,
        flushes=args.flushes,
        compacts=args.compacts,
        limit=args.limit,
    )
    print(
        format_report(
            report,
            model=args.model,
            seed=args.seed,
            writes=args.writes,
            limit=args.limit,
        )
    )
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
