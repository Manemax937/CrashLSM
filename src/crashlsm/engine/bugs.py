"""Planted-bug switches. Each one introduces a single realistic mistake (README section 9)."""

from collections.abc import Iterator
from contextlib import contextmanager

KNOWN = {
    "M1": "write acknowledged before fsync",
    "M2": "no directory fsync after the manifest rename",
    "M3": "manifest overwritten in place, no temp file and rename",
    "M4": "log replay ignores the payload checksum",
    "M5": "log replay continues past a corrupt record",
    "M6": "new table not fsynced before the manifest names it",
    "M7": "old tables unlinked before the compaction manifest is durable",
    "M8": "recovery forgets the sequence numbers already in tables",
    # Not in the README list: these two only show up when recovery itself is crashed (Step 3).
    "N1": "log replay does not cut the damaged tail",
    "N2": "log replay rewrites the log in place instead of just syncing it",
}

_active: set[str] = set()


def active(bug: str) -> bool:
    return bug in _active


@contextmanager
def planted(*bugs: str) -> Iterator[None]:
    """Turn the named bugs on for the duration of a `with` block."""
    unknown = set(bugs) - KNOWN.keys()
    if unknown:
        raise ValueError(f"unknown bugs: {sorted(unknown)}")
    _active.update(bugs)
    try:
        yield
    finally:
        _active.difference_update(bugs)
