# SSTable flush and compaction

The engine currently provides the immutable SSTable format and its file I/O
primitives in `src/crashlsm/engine/sstable.py`. The database does not yet flush
its memtable to SSTables or manage table generations.

## Writing a table

`encode_table` accepts keys in strictly increasing order and encodes each
`(key, value)` pair as lengths followed by the key and value. A `None` value is
stored as a tombstone. The file ends with a sparse index, a footer containing
the index offset, entry count, and magic number, and a CRC covering the file
contents before the checksum field.

`write_table` creates the named file, writes the encoded table, then calls
`fsync` on the file and directory. This makes the table contents and its name
durable before the call returns.

## Reading a table

`read_table` checks the footer magic and checksum before returning a `Table`.
`Table.items` reads all entries; `Table.lookup` uses the sparse index to read
only the relevant data block. A lookup returns `None` when the key is absent,
and a `Hit` whose value is `None` when the key is a tombstone.

## Flush and compaction

A flush would write the sorted contents of a memtable as a new immutable table.
Compaction (merge all tables into one) would combine tables while retaining the
newest value for each key. Tombstones can only be discarded when doing so
cannot reveal an older value from another table.

Flush and compaction orchestration, including table discovery, generation
ordering, and crash-safe replacement of old tables, is not implemented yet.
