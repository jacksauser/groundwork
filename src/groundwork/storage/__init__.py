"""A minimal Storage interface with local-disk and S3 backends.

Swap backends by config, not code. Keys are caller-computed; see
``content_address`` for sha256 content-addressing (identical bytes → identical
key → free deduplication).
"""

from groundwork.storage.base import Storage
from groundwork.storage.keys import content_address
from groundwork.storage.local import LocalStorage
from groundwork.storage.s3 import S3Storage

__all__ = ["Storage", "LocalStorage", "S3Storage", "content_address"]
