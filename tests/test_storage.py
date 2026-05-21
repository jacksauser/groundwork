import time

import pytest

from groundwork.storage import LocalStorage, content_address
from groundwork.storage.s3 import _full_key


def test_local_round_trip(tmp_path):
    s = LocalStorage(tmp_path)
    assert s.save("a/b.txt", b"hello") == "a/b.txt"
    assert s.read("a/b.txt") == b"hello"


def test_local_missing_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        LocalStorage(tmp_path).read("nope")


def test_local_traversal_guard(tmp_path):
    with pytest.raises(ValueError):
        LocalStorage(tmp_path).save("../escape.txt", b"x")


def test_local_prune_caps_file_count(tmp_path):
    s = LocalStorage(tmp_path, max_files=2)
    for i in range(4):
        s.save(f"f{i}.txt", b"x")
    files = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert len(files) <= 2


def test_local_prune_keeps_newest_and_never_over_prunes(tmp_path):
    # Incremental saves: while under the cap, nothing is pruned; once over,
    # only the oldest beyond the cap go. (Regression: under-cap must not delete.)
    s = LocalStorage(tmp_path, max_files=3)
    for i in range(5):
        s.save(f"f{i}.txt", b"x")
        time.sleep(0.01)  # distinct mtimes on fast filesystems
    remaining = sorted(p.name for p in tmp_path.iterdir() if p.is_file())
    assert remaining == ["f2.txt", "f3.txt", "f4.txt"]


def test_content_address_is_stable_and_distinct():
    k1 = content_address(b"same", prefix="up", suffix=".jpg")
    k2 = content_address(b"same", prefix="up", suffix=".jpg")
    k3 = content_address(b"different", prefix="up", suffix=".jpg")
    assert k1 == k2
    assert k1 != k3
    assert k1.startswith("up/") and k1.endswith(".jpg")


def test_s3_full_key():
    assert _full_key("", "a/b.jpg") == "a/b.jpg"
    assert _full_key("data", "a/b.jpg") == "data/a/b.jpg"
