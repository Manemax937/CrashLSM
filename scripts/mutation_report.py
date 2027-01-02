import argparse
import json

from crashlsm.explore.mutation import run_mutation_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the planted-bug mutation report")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--tiny", action="store_true")
    args = parser.parse_args()

    results = run_mutation_report(tiny=args.tiny)
    rows = [
        {
            "bug": result.bug,
            "posix_weak": "caught" if result.posix_caught else "missed",
            "strict": "caught" if result.strict_caught else "control-clean",
            "invariant": result.invariant,
            "first_crash_point": result.crash_point,
            "images": result.images,
        }
        for result in results
    ]
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        print("bug  posix-weak  strict control  invariant  first crash  images")
        for row in rows:
            print(
                f"{row['bug']:<4} "
                f"{row['posix_weak']:<12} "
                f"{row['strict']:<16} "
                f"{row['invariant']:<18} "
                f"{row['first_crash_point']!s:<12} "
                f"{row['images']}"
            )
        posix_count = sum(result.posix_caught for result in results)
        strict_count = sum(result.strict_caught for result in results)
        planted_count = len(results)
        print(f"posix-weak: {posix_count}/{planted_count}")
        print(f"strict: {strict_count}/{planted_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
