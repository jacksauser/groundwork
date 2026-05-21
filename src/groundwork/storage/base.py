from __future__ import annotations

from abc import ABC, abstractmethod


class Storage(ABC):
    @abstractmethod
    def save(self, key: str, data: bytes) -> str:
        """Persist bytes under a caller-computed key. Returns the canonical key
        used to address the object."""
        ...

    @abstractmethod
    def read(self, key: str) -> bytes:
        """Read bytes back for a key. Raises ``FileNotFoundError`` if absent."""
        ...
