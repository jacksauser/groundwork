from __future__ import annotations

import hashlib


def content_address(data: bytes, *, prefix: str = "", suffix: str = "") -> str:
    """Build a content-addressed key from the sha256 of ``data``.

    Identical bytes always produce the same key, which gives free deduplication.
    ``prefix`` (e.g. ``"uploads"``) and ``suffix`` (e.g. ``".jpg"``) are optional.
    """
    digest = hashlib.sha256(data).hexdigest()
    name = f"{digest}{suffix}"
    prefix = prefix.strip("/")
    return f"{prefix}/{name}" if prefix else name
