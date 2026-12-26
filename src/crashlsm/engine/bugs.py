from collections.abc import Iterator
from contextlib import contextmanager

KNOWN = {
    "M1": "write acknowledged before fsync",
    "M4": "log replay ignores the payload checksum",
    "M5": "log replay continues past a corrupt record",
}


_active: set[str] = set()


def active(bug: str) -> bool:
    return bug in _active


@contextmanager
def planted(*bugs: str) -> Iterator[None]:
    unknown = set(bugs) - KNOWN.keys()
    if unknown:
        raise ValueError(f"unknown bugs: {sorted(unknown)}")
    _active.update(bugs)
    try:
        yield
    finally:
        _active.difference_update(bugs)
