"""Workloads: sequences of operations that can be remade exactly from a seed."""

import random
from collections.abc import Sequence
from dataclasses import dataclass

from crashlsm.engine.db import DB


@dataclass(frozen=True)
class Write:
    key: bytes
    value: bytes | None  # None means delete
    sync: bool = False


@dataclass(frozen=True)
class Flush:
    """Move the memtable into a table. When it returns, everything before it is durable."""

    sync: bool = True


@dataclass(frozen=True)
class Compact:
    """Merge all live tables into one table."""

    sync: bool = True


type Op = Write | Flush | Compact


def apply(db: DB, op: Op) -> None:
    match op:
        case Flush():
            db.flush()
        case Compact():
            db.compact()
        case Write(key, None, sync):
            db.delete(key, sync=sync)
        case Write(key, value, sync):
            assert value is not None
            db.put(key, value, sync=sync)


def keys_of(workload: Sequence[Op]) -> list[bytes]:
    return sorted({op.key for op in workload if isinstance(op, Write)})


def from_keys(
    seed: int,
    length: int,
    names: Sequence[bytes],
    value_size: int = 0,
    prefix: str = "v",
    flushes: bool = False,
    compacts: bool = False,
) -> list[Op]:
    """The same seed always gives the same workload. Every value is unique.

    `value_size` pads values so a record can span several sectors. `prefix` keeps the values of
    one workload distinct from another's. With `flushes`, a flush follows a write now and then.
    """
    rng = random.Random(seed)
    ops: list[Op] = []
    for n in range(length):
        value = None if rng.random() < 0.25 else f"{prefix}{n}-".encode().ljust(value_size, b"x")
        ops.append(Write(rng.choice(names), value, rng.random() < 0.4))
        if flushes and rng.random() < 0.2:
            ops.append(Flush())
        if compacts and rng.random() < 0.1:
            ops.append(Compact())
    return ops


def generate(
    seed: int,
    length: int,
    keys: int = 4,
    value_size: int = 0,
    flushes: bool = False,
    compacts: bool = False,
) -> list[Op]:
    names = [f"k{i}".encode() for i in range(keys)]
    return from_keys(seed, length, names, value_size, flushes=flushes, compacts=compacts)
