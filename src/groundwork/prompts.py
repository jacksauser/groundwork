"""File-based, versioned prompt loading.

Prompts live as files in a directory (``v1.md``, ``v2.md``, …). The active
version is chosen explicitly so every run is reproducible; if the requested
version is missing, fall back to the first available one with a logged warning
rather than crashing.
"""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class PromptLibrary:
    def __init__(self, directory: str | Path, suffix: str = ".md") -> None:
        self._dir = Path(directory)
        self._suffix = suffix

    def available(self) -> list[str]:
        """Sorted basenames of prompt files, e.g. ``['v1', 'v2']``."""
        if not self._dir.exists():
            return []
        return sorted(p.stem for p in self._dir.glob(f"*{self._suffix}"))

    def read(self, name: str) -> str | None:
        """Read one prompt by basename, or ``None`` if it doesn't exist."""
        path = self._dir / f"{name}{self._suffix}"
        return path.read_text(encoding="utf-8").strip() if path.exists() else None

    def active(self, preferred: str, *, fallback: bool = True) -> str:
        """Resolve the active prompt text.

        Returns ``preferred`` if present. Otherwise, when ``fallback`` is on,
        returns the first available prompt (logging a warning). Raises
        ``FileNotFoundError`` if nothing can be resolved.
        """
        text = self.read(preferred)
        if text is not None:
            return text
        if fallback:
            available = self.available()
            if available:
                logger.warning(
                    "Prompt %r missing in %s; falling back to %r",
                    preferred,
                    self._dir,
                    available[0],
                )
                return self.read(available[0]) or ""
        raise FileNotFoundError(f"No prompt {preferred!r} in {self._dir}")
