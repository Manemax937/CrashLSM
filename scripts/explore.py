"""Crash a seeded random workload at every point and report what recovery got wrong.

    python scripts/explore.py --seed 3 --writes 12 --model posix-weak
    python scripts/explore.py --seed 3 --plant-m1      # see a failure report

Exit status is 0 if no violation was found, 1 otherwise.
"""

import argparse

from crashlsm.engine import db as db_module
from crashlsm.engine.wal import Record, append_record
from crashlsm.explore.explorer import explore
from crashlsm.explore.report import format_report
from crashlsm.explore.workload import generate
from crashlsm.vfs.interface import VFS, FileId
from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, STRICT

MODELS = {model.name: model for model in (STRICT, POSIX_WEAK, ADVERSARIAL)}


def plant_m1() -> None:
    """Planted bug M1: acknowledge a write without syncing. Temporary: Step 5 adds bugs.py."""

    def forgetful(fs: VFS, file: FileId, record: Record, *, sync: bool) -> None:
        append_record(fs, file, record, sync=False)

    db_module.append_record = forgetful


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--writes", type=int, default=12)
    parser.add_argument("--keys", type=int, default=4)
    parser.add_argument("--model", choices=sorted(MODELS), default="posix-weak")
    parser.add_argument(
        "--limit", type=int, default=4096, help="most images checked per crash point"
    )
    parser.add_argument("--show-workload", action="store_true")
    parser.add_argument("--plant-m1", action="store_true", help="plant the missing-fsync bug")
    args = parser.parse_args()

    if args.plant_m1:
        plant_m1()
    workload = generate(args.seed, args.writes, args.keys)
    if args.show_workload:
        for number, write in enumerate(workload, start=1):
            what = "delete" if write.value is None else f"put {write.value.decode()}"
            sync = "  (sync)" if write.sync else ""
            print(f"  op {number:<3} {what:<10} key {write.key.decode()}{sync}")
    report = explore(workload, MODELS[args.model], limit=args.limit, seed=args.seed)
    print(
        format_report(
            report, model=args.model, seed=args.seed, writes=args.writes, limit=args.limit
        )
    )
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
