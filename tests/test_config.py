from groundwork.config import csv_list, csv_set, merge_tiers, read_toml


def test_csv_list_trims_and_drops_empties():
    assert csv_list("a, b ,,c,") == ["a", "b", "c"]


def test_csv_set_dedupes():
    assert csv_set("a,a,b") == {"a", "b"}


def test_read_toml_missing_returns_empty(tmp_path):
    assert read_toml(tmp_path / "nope.toml") == {}


def test_read_toml_parses(tmp_path):
    p = tmp_path / "c.toml"
    p.write_text('model = "x"\n')
    assert read_toml(p) == {"model": "x"}


def test_merge_tiers_overlays_overrides():
    defaults = {"free": {"limit": 3, "window": 24}, "pro": {"limit": -1, "window": 0}}
    merged = merge_tiers(defaults, {"free": {"limit": 5}})
    assert merged["free"] == {"limit": 5, "window": 24}
    assert merged["pro"] == {"limit": -1, "window": 0}


def test_merge_tiers_ignores_unknown_and_handles_none():
    assert "enterprise" not in merge_tiers({"free": {"limit": 1}}, {"enterprise": {}})
    assert merge_tiers({"free": {"limit": 1}}) == {"free": {"limit": 1}}
