"""Persistence models as data. See docs/MODEL.md."""

from dataclasses import dataclass
from enum import Enum


class Filler(Enum):
    ZEROS = "zeros"
    GARBAGE = "garbage"


@dataclass(frozen=True)
class PersistenceModel:
    name: str
    immediate: bool = False
    ordered_namespace: bool = True
    filler: Filler = Filler.ZEROS


STRICT = PersistenceModel("strict", immediate=True)
POSIX_WEAK = PersistenceModel("posix-weak")
ADVERSARIAL = PersistenceModel("adversarial", ordered_namespace=False, filler=Filler.GARBAGE)
