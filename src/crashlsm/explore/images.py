import itertools
import math
import random

from crashlsm.vfs.simfs import SimFS, Slot

type Choice = dict[Slot, int]


def total(fs: SimFS) -> int:
    return math.prod(fs.slots().values())


def choices(fs: SimFS, limit: int, seed: int) -> list[Choice]:
    slots = fs.slots()
    counts = list(slots.values())
    if total(fs) <= limit:
        picked = set(itertools.product(*(range(n) for n in counts)))
    else:
        rng = random.Random(seed)
        picked = {tuple(0 for _ in counts), tuple(n - 1 for n in counts)}
        while len(picked) < limit:
            picked.add(tuple(rng.randrange(n) for n in counts))
    return [dict(zip(slots, options, strict=True)) for options in sorted(picked)]
