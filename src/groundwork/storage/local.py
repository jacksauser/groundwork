from __future__ import annotations

import logging
from pathlib import Path

from groundwork.storage.base import Storage

logger = logging.getLogger(__name__)


class LocalStorage(Storage):
    """Local-disk Storage. When ``max_files`` is set, prunes the oldest files
    after each save to cap disk usage (handy for a dev/cache directory)."""

    def __init__(self, root: str | Path, max_files: int | None = None) -> None:
        self._root = Path(root).resolve()
        self._max_files = max_files
        self._root.mkdir(parents=True, exist_ok=True)

    def save(self, key: str, data: bytes) -> str:
        dest = self._resolve(key)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        logger.debug("Saved %d bytes to %s", len(data), dest)
        if self._max_files is not None:
            self._prune()
        return key

    def read(self, key: str) -> bytes:
        path = self._resolve(key)
        if not path.is_file():
            raise FileNotFoundError(key)
        return path.read_bytes()

    def _resolve(self, key: str) -> Path:
        path = (self._root / key).resolve()
        if not path.is_relative_to(self._root):
            raise ValueError(f"Key {key!r} escapes storage root")
        return path

    def _prune(self) -> None:
        if self._max_files is None:
            return
        files = sorted(
            (p for p in self._root.rglob("*") if p.is_file()),
            key=lambda p: p.stat().st_mtime,
        )
        excess = len(files) - self._max_files
        if excess <= 0:
            return
        for p in files[:excess]:
            try:
                p.unlink()
            except OSError as exc:
                logger.warning("Could not prune %s: %s", p, exc)
