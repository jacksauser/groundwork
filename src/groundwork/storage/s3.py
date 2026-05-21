from __future__ import annotations

import logging

from groundwork.storage.base import Storage

logger = logging.getLogger(__name__)


def _full_key(prefix: str, key: str) -> str:
    return f"{prefix}/{key}" if prefix else key


class S3Storage(Storage):
    """S3-backed Storage. Requires the optional ``boto3`` dependency
    (``pip install groundwork[s3]``) and AWS credentials in the environment
    (env vars or an instance role). The bucket must already exist."""

    def __init__(
        self, bucket: str, prefix: str = "", region: str | None = None
    ) -> None:
        if not bucket:
            raise ValueError("S3Storage requires a bucket name")
        try:
            import boto3
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "S3Storage needs boto3 — install with: pip install groundwork[s3]"
            ) from exc
        self._bucket = bucket
        self._prefix = prefix.strip("/")
        self._client = boto3.client("s3", region_name=region)

    def save(self, key: str, data: bytes) -> str:
        full = _full_key(self._prefix, key)
        self._client.put_object(Bucket=self._bucket, Key=full, Body=data)
        logger.debug("Uploaded %d bytes to s3://%s/%s", len(data), self._bucket, full)
        return full

    def read(self, key: str) -> bytes:
        full = _full_key(self._prefix, key)
        try:
            obj = self._client.get_object(Bucket=self._bucket, Key=full)
        except self._client.exceptions.NoSuchKey as exc:
            raise FileNotFoundError(key) from exc
        return obj["Body"].read()
