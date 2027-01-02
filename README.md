# CrashLSM

CrashLSM is a small, deterministic crash-consistency project for a Python LSM-style key/value
store backed by a sector-granularity SimFS model.

## Results

| Metric | Measured value |
| --- | --- |
| Caught / planted, posix-weak | 10 / 10 (M1-M8 plus extras N1-N2) |
| Caught / planted, strict control | 3 / 10 |
| M3 / M8 / N2 strict result | Model-independent bugs; strict is not a clean control |
| Correct-engine explore | Zero violations in fixed flush/compaction run |
| M5 fuzz | Reproduced with seed 1, 200 rounds, 700-byte values |

Run `python scripts/mutation_report.py` to recompute the fixed-seed table.

## How bugs are found

M4/M5 use padded values, M2/M6 use flushes, M7 uses flushes and compaction, and M8/N1/N2 use
nested recovery. M3 and N2 are not hidden by the strict model.

## Limitations

Exploration is bounded by workload length and sampled images. The model is abstract and
single-threaded. Passing is evidence under the stated model and bounds, not proof of correctness.

## Demo

See [docs/DEMO.md](docs/DEMO.md).

Open [`viewer/index.html`](viewer/index.html) directly to replay the bundled M2 example, or use
**Load failure.json** to inspect another exported case.

![CrashLSM Viewer showing an M2 durability failure, timeline, and disk image](viewer/screenshot.png)
