 # Design decisions

- **Python:** It provides a small, readable model and deterministic tests.
- **512-byte sectors:** This is the smallest unit in the abstract disk model.
- **One writer:** A single mutation path avoids concurrency semantics that would obscure crash
  consistency.
- **Flat directory:** All live and garbage files are in one directory.
- **No `pwrite`:** Appends and truncates make sector histories straightforward.
- **Manifest commit point:** Temp write, fsync, atomic rename, and directory fsync commit state.
- **Unlinked old files skip directory sync:** A lost deletion only leaves garbage and recovery
  removes it; syncing after unlink could hide M2.
- **Rejected version 1 features:** Bloom filters, multiple levels, RealFS, concurrency, and LazyFS.