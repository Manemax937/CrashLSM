# Three-minute demo

1. Run `python scripts/explore.py --seed 3 --writes 12 --flushes --compacts --model posix-weak`.
   The correct engine prints zero violations.
2. Run `python scripts/explore.py --seed 1 --writes 20 --flushes --compacts --bug M7 --model posix-weak`.
   It reports I4 recovery failures for a compaction commit bug.
3. Run `python scripts/explore.py --seed 3 --bug M2 --flushes --show-workload --limit 256`.
   Explain the acknowledged write, crash, recovery state, and I1 durability violation.
4. Repeat M2 under `--model strict`; it is clean because strict control hides lost directory rename
   persistence.
5. Run `python scripts/mutation_report.py --json` and summarize caught/strict totals.
