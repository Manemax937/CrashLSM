"""Workloads: sequences of writes that can be remade exactly from a seed."""

import random
from dataclasses import dataclass

from crashlsm.engine.db import DB


@dataclass(frozen=True)
class Write:
    key: bytes
    value: bytes | None  # None means delete
    sync: bool = False


def apply(db: DB, write: Write) -> None:
    if write.value is None:
        db.delete(write.key, sync=write.sync)
    else:
        db.put(write.key, write.value, sync=write.sync)


def generate(seed: int, length: int, keys: int = 4, value_size: int = 0) -> list[Write]:
    """The same seed always gives the same workload. Every value is unique.

    `value_size` pads values so a record can span several sectors.
    """
    rng = random.Random(seed)
    names = [f"k{i}".encode() for i in range(keys)]
    writes = []
    for n in range(length):
        value = None if rng.random() < 0.25 else f"v{n}-".encode().ljust(value_size, b"x")
        writes.append(Write(rng.choice(names), value, rng.random() < 0.4))
    return writes
