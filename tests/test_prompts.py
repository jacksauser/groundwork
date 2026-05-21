import pytest

from groundwork.prompts import PromptLibrary


def test_available_and_read(tmp_path):
    (tmp_path / "v1.md").write_text("first")
    (tmp_path / "v2.md").write_text("second")
    lib = PromptLibrary(tmp_path)
    assert lib.available() == ["v1", "v2"]
    assert lib.read("v1") == "first"
    assert lib.read("missing") is None


def test_active_prefers_requested(tmp_path):
    (tmp_path / "v1.md").write_text("one")
    (tmp_path / "v2.md").write_text("two")
    assert PromptLibrary(tmp_path).active("v2") == "two"


def test_active_falls_back_to_first_available(tmp_path):
    (tmp_path / "v1.md").write_text("one")
    assert PromptLibrary(tmp_path).active("v9") == "one"


def test_active_without_fallback_raises(tmp_path):
    (tmp_path / "v1.md").write_text("one")
    with pytest.raises(FileNotFoundError):
        PromptLibrary(tmp_path).active("v9", fallback=False)
