# Flush, compaction and recovery protocol

This is the design for Step 4. The code must follow it, and every planted bug (README section 9)
is one deliberate departure from it. If the protocol changes, change this file first.

## Files

All files live in one flat directory.

| File | Purpose |
| --- | --- |
| `MANIFEST` | The current truth: which tables and which log are live |
| `MANIFEST.tmp` | A new manifest being prepared. Never trusted |
| `wal-NNNNNN` | The write-ahead log for writes not yet in a table. Exactly one is live |
| `sst-NNNNNN.sst` | Immutable sorted tables, oldest first |

The manifest holds: the live log's number, the live tables in order from oldest to newest, the
sequence number of the last record that is inside a table (`flushed_seq`), and the next free file
number. It is stored with a checksum.

Rule: **a file the manifest does not name is garbage.** Recovery deletes it.

## Flush (memtable to table)

Writes stop while a flush runs (one thread), so no write can arrive in the middle.

1. Write `sst-N`: create, append, `fsync(file)`, `fsync(dir)`.
2. Create the new log `wal-M`, `fsync(dir)`.
3. Write the new manifest: create `MANIFEST.tmp`, append, `fsync(file)`, `rename` to `MANIFEST`,
   `fsync(dir)`. **This last `fsync(dir)` is the commit point.** It names table N, log M, and
   `flushed_seq` = the last sequence number.
4. Delete the old log. No directory sync: a lost delete only leaves garbage, which recovery removes.
5. Clear the memtable and write to log M from now on.

The old log is deleted only after the commit point, and the new log exists before it.

**Why step 4 has no directory sync.** It is not needed, because a lost delete is harmless. It would
also be harmful to the *testing*: a later `fsync(dir)` would also make the manifest `rename`
durable, so a missing sync at step 3 (bug M2) would be silently repaired a moment later and the
bug could never be seen. The commit point must be its own explicit sync.

## Compaction (merge all tables into one)

1. Merge every table into one new table, newest value winning. Tombstones can be dropped, because
   every older table is being merged too. Write it exactly as flush step 1.
2. Write a manifest that names only the new table, as in flush step 3. This is the commit point.
3. Delete the old tables. No directory sync, for the same reason as flush step 4.

## Recovery

1. If there is no `MANIFEST`, this is a new database. Delete every file, then create `wal-000001`
   and a first manifest with the same protocol as a flush.
2. Read `MANIFEST`. A bad checksum is an error. A correct engine never leaves one, because the
   manifest is only ever replaced by `rename`.
3. Delete every file the manifest does not name (including `MANIFEST.tmp`), then `fsync(dir)`.
4. Open every table the manifest names. Each must pass its footer checksum.
5. Replay the named log, skipping any record with `seq <= flushed_seq`, and cut the log at the first
   damaged record (as in Step 2).
6. The next sequence number is `max(flushed_seq, last replayed seq) + 1`.

## What a crash can do at each point

| Crash lands... | What recovery sees | Result |
| --- | --- | --- |
| Before flush step 3 commits | Old manifest, old log. New table and new log are garbage | Nothing changed, nothing lost |
| After the commit, before step 4 | New manifest. Old log is garbage | Data is in the table |
| After step 4 | New manifest, old log gone | Normal |

## Where each planted bug departs from the protocol

| Bug | Departure | Why it hurts |
| --- | --- | --- |
| M2 | No `fsync(dir)` after the manifest `rename` | The commit is not durable. A synced write made after the flush goes into log M, but recovery still sees the old manifest, calls log M garbage, and deletes it |
| M3 | Overwrite `MANIFEST` in place instead of temp file and `rename` | A crash leaves a half-written manifest: recovery fails. Truncate and write are two steps, so this is wrong even on a perfect disk (`strict` does not hide it) |
| M6 | No `fsync(file)` of the table in flush step 1 | The manifest names a table whose contents were lost |
| M7 | Delete old tables before the new manifest is durable | A crash leaves the old manifest naming deleted tables |
| M8 | Recovery sets the next sequence number from the log only, ignoring `flushed_seq` | After a flush and restart, new records reuse old numbers and are skipped as "already flushed" |

M1, M4 and M5 live in the log code and are already in place. M2 and M8 need Step 4 pieces 3 and 4:
they only matter once there is a flush.

## Open limits

- One log, one level, one compaction strategy. Bloom filters and levels are version 2.
- Tombstones are dropped only by a full compaction.
- A table is read whole to check its checksum when it is opened. That is fine at this size.