import hashlib

from crashlsm.explore.explorer import explore
from crashlsm.explore.mutation import run_mutation_report
from crashlsm.explore.workload import generate
from crashlsm.vfs.models import POSIX_WEAK


def main() -> int:
    results = run_mutation_report(tiny=True)
    posix = sum(result.posix_caught for result in results)
    strict = sum(result.strict_caught for result in results)
    median_images = sorted(result.images for result in results if result.posix_caught)
    median = median_images[len(median_images) // 2] if median_images else 0

    workload = generate(0, 8)
    hashes: set[str] = set()
    for seed in range(100):
        report = explore(workload, POSIX_WEAK, limit=64, seed=seed)
        digest = hashlib.sha256(repr(report.failures).encode()).hexdigest()
        hashes.add(digest)

    print(f"Caught / planted, posix-weak | {posix}/{len(results)}")
    print(f"Caught / planted, strict control | {strict}/{len(results)}")
    print(f"Median images to first detection | {median}")
    print(f"Reproducibility | {len(hashes)}/100")
    print("Images per second | not measured")
    print("Real bugs found in own engine before planting | 0 engine bugs")
    print("Harness/design findings | sector history, phantom, M3, M2 fsync design")
    print("Shrink ratio | not measured")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
