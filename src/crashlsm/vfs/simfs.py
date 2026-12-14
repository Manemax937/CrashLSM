from collections.abc import Mapping
from dataclasses import dataclass, field

from crashlsm.vfs.interface import FileId
from crashlsm.vfs.models import POSIX_WEAK, PersistenceModel

SECTOR = 512

@dataclass(frozen = True)
class Op:
    kind : str
    name : str = ""
    dst : str = ""
    file : int = -1
    data : bytes = b""
    soze : int = 0

@dataclass(frozen = True)
class NamespaceChange:
    kind : str
    name : str
    file : FileId
    dst : str = ""

    def apply(self, names : dict[str, FileId]) -> None:
        if self.kind == "create":
            names[self.name] = self.file
        elif self.kind == "unlink":
            names.pop(self.name, None)
        else:
            if names.get(self.name) == self.file:
                del names[self.name]
            names[self.dst] = self.file

@dataclass
class _File:
    volatile : bytearray = field(default_factory = bytearray)
    durable : bytes = b""
    sizes : list[int] = field(default_factory =lambda:[0])
    versions : dict[int, list[bytes]] = field(default_factory = dict)

    def sync(self) -> None:
        self.durable = bytes(self.volatile)
        self.sizes = [len(self.durable)]
        self.versions = {}

    def record(self, start: int, end : int) -> None:
        _push(self.sizes, len(self.volatile))
        for sector in range(start // SECTOR, (end + SECTOR - 1) // SECTOR):
              low = sector * SECTOR
              now = bytes(self.volatile[low: low + SECTOR])
              synced = self.durable[low : low + SECTOR]
              if sector in self.versions:
                  _push(self.versions[sector], now)
              elif now != synced:
                  self.versions[sector] = [synced , now]

def _push[T](history : list[T], value : T) -> None:
    if value in history[1:]:
        del history[history.index(value, 1)]
    if history[-1] != value:
        history.append(value)

class SimFS:
    def __init__(
            self, model : PersistenceModel = POSIX_WEAK, files : Mapping[str, bytes] | None = None

    ) -> None:
        self.model = model
        self.initial = dict(files or {})
        self.trace : list[Op] = []
        self._files : dict[FileId, _File] = {}
        self._names : dict[str, FileId] = {}
        for name, content in sorted(self.initial.items()):
            file = FileId(len(self._files))
            self._files[file] = _File(bytearray(content), contentm [len(content)])
            self._names[name] = file
        self._durable_names = dict(self._names)
        self._pending : list[NamespaceChange] = []

#Operations

