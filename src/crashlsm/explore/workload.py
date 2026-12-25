import random
from dataclasses import dataclass

from crashlsm.engine.db import DB


@dataclass(frozen=True)
class Write:
    key: bytes
    value: bytes | None
    sync: bool = False


def apply(db: DB, write: Write) -> None:
    if write.value is None:
        db.delete(write.key, sync=write.sync)
    else:
        db.put(write.key, write.value, sync=write.sync)


def generate(seed: int, length: int, keys: int = 4) -> list[Write]:
    rng = random.Random(seed)
    names = [f"k{i}".encode() for i in range(keys)]
    writes = []
    for n in range(length):
        value = None if rng.random() < 0.25 else f"v{n}".encode()
        writes.append(Write(rng.choice(names), value, rng.random() < 0.4))
    return writes
